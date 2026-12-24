-- Creates the FAQ table for the Sahaay classroom demo.
-- All data is fictional. Run this file once.
-- begin/commit means it either all succeeds or nothing is changed.

begin;

-- 1. Create the table.
create table public.faq_entries (
  id bigint generated always as identity primary key,
  question text not null,
  answer text not null,
  is_published boolean not null default false,
  created_at timestamptz not null default now()
);

-- 2. Turn on Row Level Security. With no policy, visitors see no rows.
alter table public.faq_entries enable row level security;

-- 3. Let website visitors read the table, and nothing else.
-- "anon" is a visitor who is not logged in; "authenticated" is one who is.
revoke all on table public.faq_entries from public, anon, authenticated;
grant select on table public.faq_entries to anon, authenticated;

-- 4. Limit that reading to published rows.
-- There are deliberately no insert, update or delete policies.
create policy "Public can read published FAQs"
  on public.faq_entries
  for select
  to anon, authenticated
  using (is_published = true);

-- 5. Add three fictional FAQs.
insert into public.faq_entries (question, answer, is_published)
values
  (
    'Where is my order?',
    'Sample order DEMO-1024 has left our pretend warehouse and should arrive in 2 days.',
    true
  ),
  (
    'How do I return an item?',
    'In this demo shop, you can return unused items within 14 days of delivery.',
    true
  ),
  (
    'Can I change my delivery address?',
    'Yes. In this demo shop, you can change the address until the order is shipped.',
    true
  );

commit;
