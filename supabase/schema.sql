-- Woods Hole Landscape Co. — Supabase schema (schema: woodshole_landscape) in the shared "james-sites" project.
-- Lives in its OWN schema. Never touches other sites' tables, the Site URL, or auth.users triggers.
-- Safe to re-run.
-- Security model (Row Level Security on every table):
--   * The public (role anon) can only INSERT a contact message or an estimate request. No reads.
--   * Only admins (rows in woodshole_landscape.admins) can read/update/delete.
--   * The website talks to the database through the edge function "woodshole-landscape-api", which
--     runs each insert as role anon inside a transaction, so these RLS rules apply.
--   * Because the function connects straight to Postgres, you do NOT need to expose this schema in
--     the Data API settings.

create schema if not exists woodshole_landscape;

create table if not exists woodshole_landscape.admins (
  user_id    uuid primary key references auth.users (id) on delete cascade,
  note       text,
  created_at timestamptz not null default now()
);

create table if not exists woodshole_landscape.contact_messages (
  id           uuid primary key,
  created_at   timestamptz not null default now(),
  name         text not null check (char_length(name) between 1 and 120),
  email        text not null check (char_length(email) <= 200 and email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
  phone        text check (phone is null or char_length(phone) between 7 and 30),
  message      text not null check (char_length(message) between 1 and 4000),
  page         text check (char_length(page) <= 200),
  client_hash  text check (char_length(client_hash) <= 64),
  email_status text not null default 'not_sent'
);

create table if not exists woodshole_landscape.estimate_requests (
  id            uuid primary key,
  created_at    timestamptz not null default now(),
  name          text not null check (char_length(name) between 1 and 120),
  email         text not null check (char_length(email) <= 200 and email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
  phone         text not null check (char_length(phone) between 7 and 30),
  property      text not null check (char_length(property) between 2 and 300),   -- address or town
  property_size text check (char_length(property_size) <= 60),
  sun_shade     text check (char_length(sun_shade) <= 60),
  exposure      text check (char_length(exposure) <= 80),                         -- salt spray / wind
  services      text[] not null default '{}' check (cardinality(services) <= 10),
  preferred_date text check (char_length(preferred_date) <= 60),
  notes         text check (char_length(notes) <= 3000),
  source        text not null default 'chatbot' check (source in ('chatbot','form')),
  client_hash   text check (char_length(client_hash) <= 64),
  email_status  text not null default 'not_sent'
);

-- Spam brake: at most 8 submissions per hour per client hash, and 120 per hour overall (per table).
create or replace function woodshole_landscape.limit_inserts() returns trigger
language plpgsql security definer set search_path = '' as $$
declare per_client int; total int;
begin
  execute format('select count(*) filter (where client_hash is not distinct from $1), count(*) from woodshole_landscape.%I where created_at > now() - interval ''1 hour''', tg_table_name)
    into per_client, total using new.client_hash;
  if new.client_hash is not null and per_client >= 8 then
    raise exception 'Too many requests from your connection. Please try again later.' using errcode = '54000';
  end if;
  if total >= 120 then
    raise exception 'We are receiving a lot of requests right now. Please call or try again later.' using errcode = '54000';
  end if;
  return new;
end $$;
revoke all on function woodshole_landscape.limit_inserts() from public;

drop trigger if exists trg_limit on woodshole_landscape.contact_messages;
create trigger trg_limit before insert on woodshole_landscape.contact_messages
  for each row execute function woodshole_landscape.limit_inserts();
drop trigger if exists trg_limit on woodshole_landscape.estimate_requests;
create trigger trg_limit before insert on woodshole_landscape.estimate_requests
  for each row execute function woodshole_landscape.limit_inserts();

create or replace function woodshole_landscape.is_admin() returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from woodshole_landscape.admins where user_id = (select auth.uid()))
$$;
revoke all on function woodshole_landscape.is_admin() from public;
grant execute on function woodshole_landscape.is_admin() to authenticated;

alter table woodshole_landscape.admins            enable row level security;
alter table woodshole_landscape.contact_messages  enable row level security;
alter table woodshole_landscape.estimate_requests enable row level security;

drop policy if exists admins_read on woodshole_landscape.admins;
create policy admins_read on woodshole_landscape.admins for select to authenticated using (user_id = (select auth.uid()));

drop policy if exists contact_insert on woodshole_landscape.contact_messages;
create policy contact_insert on woodshole_landscape.contact_messages for insert to anon, authenticated with check (true);
drop policy if exists contact_admin on woodshole_landscape.contact_messages;
create policy contact_admin on woodshole_landscape.contact_messages for all to authenticated
  using (woodshole_landscape.is_admin()) with check (woodshole_landscape.is_admin());

drop policy if exists estimate_insert on woodshole_landscape.estimate_requests;
create policy estimate_insert on woodshole_landscape.estimate_requests for insert to anon, authenticated with check (true);
drop policy if exists estimate_admin on woodshole_landscape.estimate_requests;
create policy estimate_admin on woodshole_landscape.estimate_requests for all to authenticated
  using (woodshole_landscape.is_admin()) with check (woodshole_landscape.is_admin());

grant usage on schema woodshole_landscape to anon, authenticated;
grant insert on woodshole_landscape.contact_messages, woodshole_landscape.estimate_requests to anon, authenticated;
grant select, update, delete on woodshole_landscape.contact_messages, woodshole_landscape.estimate_requests to authenticated;
grant select on woodshole_landscape.admins to authenticated;

-- Admin SQL (run once, after the owner has signed up in Supabase Auth):
--   insert into woodshole_landscape.admins (user_id, note)
--   select id, 'owner' from auth.users where email = 'OWNER_EMAIL_HERE';
