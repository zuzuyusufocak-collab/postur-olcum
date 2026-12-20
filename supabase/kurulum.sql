-- Postür Ölçüm · isimsiz kullanım sayımı
-- Supabase'de: sol menü → SQL Editor → bu dosyanın tamamını yapıştır → "Run".
-- Bir kez çalıştırmak yeter. Tekrar çalıştırırsan da zarar vermez.

-- 1) Tablo: her cihaz için günde bir satır. İsim, ölçüm, kişi kodu YOK.
create table if not exists public.acilislar (
  id        bigint generated always as identity primary key,
  cihaz     uuid        not null,                 -- telefonda üretilen rastgele kod
  gun       date        not null default current_date,
  surum     text        not null default '' check (length(surum)    <= 20),
  platform  text        not null default '' check (length(platform) <= 20),
  os        text        not null default '' check (length(os)       <= 40),
  model     text        not null default '' check (length(model)    <= 60),
  dil       text        not null default '' check (length(dil)      <= 10),
  eklendi   timestamptz not null default now(),
  unique (cihaz, gun)                             -- aynı cihaz aynı gün bir kez sayılır
);

-- 2) Güvenlik: uygulama (anahtarla) sadece SATIR EKLEYEBİLİR; okuyamaz, silemez, değiştiremez.
alter table public.acilislar enable row level security;
revoke all on public.acilislar from anon, authenticated;
grant insert (cihaz, gun, surum, platform, os, model, dil) on public.acilislar to anon;

drop policy if exists "uygulama ekler" on public.acilislar;
create policy "uygulama ekler" on public.acilislar
  for insert to anon
  with check (gun between current_date - 1 and current_date + 1);

-- 3) Panel için özet: sadece giriş yapmış kullanıcı (sen) görebilir.
create or replace function public.istatistik()
returns json
language sql
security definer
set search_path = public
as $$
  select json_build_object(
    'toplam', (select count(distinct cihaz) from acilislar),
    'bugun',  (select count(distinct cihaz) from acilislar where gun = current_date),
    'hafta',  (select count(distinct cihaz) from acilislar where gun > current_date - 7),
    'ay',     (select count(distinct cihaz) from acilislar where gun > current_date - 30),
    'yeni30', (select count(*) from (select cihaz from acilislar group by cihaz having min(gun) > current_date - 30) y),
    'gunluk', (select coalesce(json_agg(x order by x.gun), '[]') from
                (select g::date as gun, (select count(distinct cihaz) from acilislar a where a.gun = g::date) as n
                   from generate_series(current_date - 29, current_date, interval '1 day') g) x),
    'modeller',    (select coalesce(json_agg(x), '[]') from (select coalesce(nullif(model,''), 'Bilinmiyor') ad, count(distinct cihaz) n from acilislar group by 1 order by 2 desc limit 15) x),
    'sistemler',   (select coalesce(json_agg(x), '[]') from (select coalesce(nullif(os,''), 'Bilinmiyor') ad, count(distinct cihaz) n from acilislar group by 1 order by 2 desc limit 15) x),
    'surumler',    (select coalesce(json_agg(x), '[]') from (select coalesce(nullif(surum,''), '?') ad, count(distinct cihaz) n from acilislar where gun > current_date - 30 group by 1 order by 2 desc) x),
    'platformlar', (select coalesce(json_agg(x), '[]') from (select coalesce(nullif(platform,''), '?') ad, count(distinct cihaz) n from acilislar group by 1 order by 2 desc) x)
  );
$$;
revoke execute on function public.istatistik() from public, anon;
grant execute on function public.istatistik() to authenticated;

-- 4) Eski kayıtlar: 13 aydan eski satırları silmek istersen şunu çalıştır:
-- delete from public.acilislar where gun < current_date - interval '13 months';
