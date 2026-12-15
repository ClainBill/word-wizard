-- Premium granted by hand: store reviewers, comps, support fixes.
--
-- The entitlements row is rewritten from RevenueCat on every webhook and
-- refresh, so a grant written straight into it would be wiped the first
-- time the user's purchases are reconciled. Grants live here instead and
-- reconcileUser (functions/_shared/revenuecat.ts) folds an active one into
-- the row; a grant only ever adds access. Service role only.
create table public.premium_grants (
  user_id     uuid primary key references auth.users (id) on delete cascade,
  reason      text not null,               -- e.g. 'store_review', 'comp'
  expires_at  timestamptz,                 -- null: until removed
  note        text,
  created_at  timestamptz not null default now()
);

alter table public.premium_grants enable row level security;
revoke all on public.premium_grants from anon, authenticated;
grant select, insert, update, delete on public.premium_grants to service_role;

-- Grant and apply in one step, for the dashboard's SQL editor:
--   select public.grant_premium('play-review@wcgill.com', 'store_review');
create or replace function public.grant_premium(p_email text, p_reason text, p_expires timestamptz default null)
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  v_user uuid;
begin
  select id into v_user from auth.users where lower(email) = lower(p_email);
  if v_user is null then
    raise exception 'no user with email %', p_email;
  end if;
  insert into public.premium_grants (user_id, reason, expires_at)
  values (v_user, p_reason, p_expires)
  on conflict (user_id) do update set reason = excluded.reason, expires_at = excluded.expires_at;
  -- Make it visible now, without waiting for a reconcile.
  insert into public.entitlements (user_id, premium, access, product_id, store, expires_at)
  values (v_user, true, case when p_expires is null then 'lifetime' else 'subscription' end,
          'grant:' || p_reason, 'manual', p_expires)
  on conflict (user_id) do update
    set premium = true, access = excluded.access, product_id = excluded.product_id,
        store = 'manual', expires_at = p_expires, updated_at = now()
    where not public.entitlements.premium;
end;
$$;
revoke all on function public.grant_premium(text, text, timestamptz) from public, anon, authenticated;
grant execute on function public.grant_premium(text, text, timestamptz) to service_role;

-- The Play reviewer account, wherever it already exists.
insert into public.premium_grants (user_id, reason)
select id, 'store_review' from auth.users where lower(email) = 'play-review@wcgill.com'
on conflict (user_id) do nothing;
