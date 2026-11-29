-- Snowy Skips online booking requests (website /book/)  —  28 Nov 2026
-- Adds ONE new table and ONE new storage bucket. Does not touch any existing app table.
-- Run once in Supabase: SQL Editor → New query → paste → Run.

-- 1. Table -------------------------------------------------------------------
create table if not exists public.booking_requests (
  id                uuid primary key,
  created_at        timestamptz not null default now(),
  status            text not null default 'new'
                    check (status in ('new','confirmed','alternative_offered','declined','cancelled','converted')),
  -- customer
  name              text not null check (char_length(name) between 1 and 120),
  phone             text not null check (char_length(phone) between 6 and 30),
  email             text check (email is null or char_length(email) <= 200),
  business_name     text check (business_name is null or char_length(business_name) <= 160),
  po_number         text check (po_number is null or char_length(po_number) <= 60),
  -- where
  address           text not null check (char_length(address) between 3 and 300),
  town              text not null check (char_length(town) <= 80),
  zone              text,
  placement_notes   text check (placement_notes is null or char_length(placement_notes) <= 1500),
  on_road           boolean not null default false,
  access_notes      text check (access_notes is null or char_length(access_notes) <= 1500),
  -- what / when
  bin_size          text not null check (bin_size in ('1.5','2','5','other')),
  bin_qty           text not null default '1' check (bin_qty in ('1','2','3','4','5+')),
  waste_type        text not null check (char_length(waste_type) <= 80),
  wants_loading     boolean not null default false,
  delivery_date     date not null,
  delivery_time     text check (delivery_time in ('Any time','Morning','Afternoon')),
  pickup_date       date,
  urgent            boolean not null default false,
  notes             text check (notes is null or char_length(notes) <= 3000),
  photo_paths       text[] not null default '{}' check (cardinality(photo_paths) <= 6),
  indicative_price  text,
  -- hire conditions acceptance (proof the customer agreed before booking)
  terms_accepted    boolean not null check (terms_accepted),
  terms_version     text not null,
  terms_accepted_at timestamptz not null default now(),
  -- housekeeping
  source            text not null default 'website',
  page_url          text,
  user_agent        text,
  office_notes      text,
  handled_by        text,
  handled_at        timestamptz
);

create index if not exists booking_requests_created_idx on public.booking_requests (created_at desc);
create index if not exists booking_requests_status_idx  on public.booking_requests (status);

-- 2. Row level security --------------------------------------------------------
alter table public.booking_requests enable row level security;

-- Website visitors (anon) may only ADD a new request. They can't read, change or delete anything.
drop policy if exists "website can submit booking requests" on public.booking_requests;
create policy "website can submit booking requests"
  on public.booking_requests for insert to anon
  with check (status = 'new' and terms_accepted and delivery_date >= (now() at time zone 'Australia/Sydney')::date - 1);

-- Signed-in office users can see and update requests.
drop policy if exists "office can read booking requests" on public.booking_requests;
create policy "office can read booking requests"
  on public.booking_requests for select to authenticated using (true);

drop policy if exists "office can update booking requests" on public.booking_requests;
create policy "office can update booking requests"
  on public.booking_requests for update to authenticated using (true) with check (true);

revoke all on public.booking_requests from anon;
grant insert on public.booking_requests to anon;
grant select, update on public.booking_requests to authenticated;

-- 3. Photo bucket (private) ------------------------------------------------------
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('booking-requests', 'booking-requests', false, 6291456, array['image/jpeg','image/png','image/webp','image/heic'])
on conflict (id) do nothing;

drop policy if exists "website can upload booking photos" on storage.objects;
create policy "website can upload booking photos"
  on storage.objects for insert to anon
  with check (bucket_id = 'booking-requests');

drop policy if exists "office can view booking photos" on storage.objects;
create policy "office can view booking photos"
  on storage.objects for select to authenticated
  using (bucket_id = 'booking-requests');
