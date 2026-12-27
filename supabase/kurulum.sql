-- Postür Ölçüm · isimsiz kullanım sayımı
-- Supabase'de: sol menü → SQL Editor → bu dosyanın tamamını yapıştır → "Run".
-- Bir kez çalıştırmak yeter. Tekrar çalıştırırsan da zarar vermez.

-- 0) Yönetici kontrolü: panel verisini SADECE senin eklediğin panel kullanıcısı görebilsin.
--    Koşullar: e-posta "@ocaklabs.panel" ile bitiyor VE hesap onaylı (Supabase'de "Add user" + "Auto confirm")
--    VE girişte iki adımlı doğrulama kodu girilmiş.
--    Biri anahtarla kendi kendine hesap açsa bile (sign up) bu ikisini birlikte sağlayamaz.
create or replace function public.yonetici()
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select coalesce((
    select u.email like '%@ocaklabs.panel' and u.email_confirmed_at is not null
      from auth.users u where u.id = auth.uid()
  ), false)
  -- İki adımlı doğrulama: şifreye ek olarak telefondaki doğrulama uygulamasının 6 haneli kodu girilmiş olmalı.
  -- (Oturumun "aal2" seviyesinde olması bunu gösterir. Panel ilk girişte kurulumu kendisi yaptırır.)
  and coalesce(auth.jwt() ->> 'aal', '') = 'aal2';
$$;
revoke execute on function public.yonetici() from public, anon;
grant execute on function public.yonetici() to authenticated;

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
language plpgsql
security definer
set search_path = public
as $$
begin
  if not public.yonetici() then raise exception 'yetkisiz' using errcode = '42501'; end if;
  return json_build_object(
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
end
$$;
revoke execute on function public.istatistik() from public, anon;
grant execute on function public.istatistik() to authenticated;

-- 4) Eski kayıtlar: 13 aydan eski satırları silmek istersen şunu çalıştır:
-- delete from public.acilislar where gun < current_date - interval '13 months';

-- =====================================================================
-- 2. SÜRÜM (admin paneli): işlem kaydı + panelin gizli ayarları
-- Bu bölüm de tekrar çalıştırılabilir. Yukarıdaki 1–3 ile birlikte tek seferde çalıştır.
-- =====================================================================

-- 5) İşlem kaydı: uygulamada ne olduğu (ölçüm kaydedildi, plan başlatıldı…).
--    Kişi kodları, notlar, isimler YOK. Açı değerleri sadece açık rızayla (aşağıda).
create table if not exists public.islemler (
  id        bigint generated always as identity primary key,
  zaman     timestamptz not null default now(),
  cihaz     uuid        not null,
  tur       text        not null check (tur in ('acilis','olcum_kaydedildi','plan_baslatildi','plan_birakildi','egzersiz_gun_tamam','csv','hata')),
  ayrinti   text        not null default '' check (length(ayrinti) <= 120),
  surum     text        not null default '' check (length(surum)    <= 20),
  platform  text        not null default '' check (length(platform) <= 20),
  model     text        not null default '' check (length(model)    <= 60)
);
create index if not exists islemler_zaman on public.islemler (zaman desc);

-- Ölçüm değerleri: SADECE ölçülen kişi kayıt ekranında açık rıza verdiyse dolu gelir (kişi kodu, isim yok).
alter table public.islemler add column if not exists kifoz  real check (kifoz  between 0 and 150);
alter table public.islemler add column if not exists lordoz real check (lordoz between 0 and 150);
alter table public.islemler add column if not exists cva    real check (cva    between 0 and 120);
alter table public.islemler add column if not exists indeks real check (indeks between 0 and 100);
alter table public.islemler add column if not exists cins   text check (cins in ('','E','K'));
alter table public.islemler add column if not exists yas    text check (length(yas) <= 10);

alter table public.islemler enable row level security;
revoke all on public.islemler from anon, authenticated;
grant insert (cihaz, tur, ayrinti, surum, platform, model, kifoz, lordoz, cva, indeks, cins, yas) on public.islemler to anon;   -- uygulama: sadece ekler
grant select on public.islemler to authenticated;                                          -- panel: okur

drop policy if exists "uygulama islem ekler" on public.islemler;
create policy "uygulama islem ekler" on public.islemler for insert to anon with check (true);
drop policy if exists "panel islem okur" on public.islemler;
create policy "panel islem okur" on public.islemler for select to authenticated using (public.yonetici());

-- Panelin özet sayıları (son 30 gün)
create or replace function public.islem_ozet()
returns json
language plpgsql
security definer
set search_path = public
as $$
begin
  if not public.yonetici() then raise exception 'yetkisiz' using errcode = '42501'; end if;
  return json_build_object(
    'bugun',  (select coalesce(json_object_agg(tur, n), '{}') from (select tur, count(*) n from islemler where zaman >= date_trunc('day', now()) group by tur) x),
    'ay',     (select coalesce(json_object_agg(tur, n), '{}') from (select tur, count(*) n from islemler where zaman > now() - interval '30 days' group by tur) x),
    'toplam', (select coalesce(json_object_agg(tur, n), '{}') from (select tur, count(*) n from islemler group by tur) x),
    'gunluk', (select coalesce(json_agg(x order by x.gun), '[]') from
                (select g::date as gun,
                        (select count(*) from islemler i where i.tur = 'olcum_kaydedildi' and i.zaman::date = g::date) as olcum
                   from generate_series(current_date - 29, current_date, interval '1 day') g) x)
  );
end
$$;
revoke execute on function public.islem_ozet() from public, anon;
grant execute on function public.islem_ozet() to authenticated;

-- 6) Panelin gizli ayarları (ör. ayarları GitHub'a yazan anahtar). Sadece giriş yapan panel kullanıcısı görür.
create table if not exists public.panel_gizli (
  ad    text primary key,
  deger text not null,
  guncel timestamptz not null default now()
);
alter table public.panel_gizli enable row level security;
revoke all on public.panel_gizli from anon, authenticated;
grant select, insert, update on public.panel_gizli to authenticated;
drop policy if exists "panel gizli" on public.panel_gizli;
create policy "panel gizli" on public.panel_gizli for all to authenticated using (public.yonetici()) with check (public.yonetici());

-- 7) Eski işlemleri silmek istersen (ör. 13 aydan eski):
-- delete from public.islemler where zaman < now() - interval '13 months';

-- 8) Otomatik temizlik: her gece 03:00'te (UTC) 13 aydan eski kayıtlar silinir.
--    Gizlilik metnindeki "13 ay sonra silinir" sözü bununla yerine gelir.
create extension if not exists pg_cron;
select cron.unschedule(jobid) from cron.job where jobname = 'eski-kayitlari-sil';
select cron.schedule('eski-kayitlari-sil', '0 3 * * *', $$
  delete from public.acilislar where gun  < current_date - interval '13 months';
  delete from public.islemler  where zaman < now()        - interval '13 months';
$$);

-- 9) Bildirimler (Firebase): telefonların bildirim adresleri + gönderilen bildirimlerin geçmişi
--    Telefon kendi kaydını sadece aşağıdaki iki fonksiyonla ekler/siler; tabloyu kimse doğrudan okuyamaz.
--    Göndermeyi "bildirim-gonder" Edge Function'ı yapar (supabase/functions/bildirim-gonder).
create table if not exists public.bildirim_cihazlar (
  cihaz  text primary key check (length(cihaz) between 8 and 64),
  token  text not null check (length(token) between 20 and 4096),
  surum  text not null default '' check (length(surum) <= 20),
  guncel timestamptz not null default now()
);
alter table public.bildirim_cihazlar enable row level security;
revoke all on public.bildirim_cihazlar from anon, authenticated;

create or replace function public.bildirim_kayit(p_cihaz text, p_token text, p_surum text default '')
returns void language plpgsql security definer set search_path = public as $$
begin
  -- Sadece uygulamanın ürettiği biçimler kabul edilir: cihaz kodu UUID, bildirim adresi Firebase karakterleri
  if p_cihaz !~ '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$' or p_token !~ '^[A-Za-z0-9:_-]+$' then
    raise exception 'gecersiz' using errcode = '22023';
  end if;
  insert into public.bildirim_cihazlar (cihaz, token, surum, guncel)
  values (p_cihaz, p_token, coalesce(left(p_surum, 20), ''), now())
  on conflict (cihaz) do update set token = excluded.token, surum = excluded.surum, guncel = now();
end $$;
create or replace function public.bildirim_sil(p_cihaz text)
returns void language sql security definer set search_path = public as $$
  delete from public.bildirim_cihazlar where cihaz = p_cihaz;
$$;
revoke execute on function public.bildirim_kayit(text, text, text) from public;
revoke execute on function public.bildirim_sil(text) from public;
grant execute on function public.bildirim_kayit(text, text, text) to anon, authenticated;
grant execute on function public.bildirim_sil(text) to anon, authenticated;

create table if not exists public.bildirimler (
  id         bigint generated always as identity primary key,
  zaman      timestamptz not null default now(),
  baslik     text not null check (length(baslik) between 1 and 80),
  metin      text not null check (length(metin) between 1 and 300),
  ekran      text not null default '' check (length(ekran) <= 30),
  gonderilen int not null default 0,
  basarisiz  int not null default 0
);
alter table public.bildirimler enable row level security;
revoke all on public.bildirimler from anon, authenticated;
grant select on public.bildirimler to authenticated;
drop policy if exists "bildirim gecmisi" on public.bildirimler;
create policy "bildirim gecmisi" on public.bildirimler for select to authenticated using (public.yonetici());

-- Panel için: kaç telefon bildirim alabiliyor?
create or replace function public.bildirim_sayisi()
returns int language sql stable security definer set search_path = public as $$
  select case when public.yonetici() then (select count(*)::int from public.bildirim_cihazlar) else null end;
$$;
revoke execute on function public.bildirim_sayisi() from public, anon;
grant execute on function public.bildirim_sayisi() to authenticated;

-- 10) Bildirim fonksiyonu için yönetici fonksiyonları: "bildirim-gonder" gizli servis anahtarı kullanmaz,
--     panelden giriş yapan yöneticinin oturumuyla bu iki fonksiyonu çağırır.
create or replace function public.bildirim_tokenlari()
returns table (cihaz text, token text) language plpgsql stable security definer set search_path = public as $$
begin
  if not public.yonetici() then raise exception 'yetkisiz' using errcode = '42501'; end if;
  return query select b.cihaz, b.token from public.bildirim_cihazlar b;
end $$;
create or replace function public.bildirim_sonuc(p_baslik text, p_metin text, p_ekran text, p_gonderilen int, p_basarisiz int, p_silinecek text[])
returns void language plpgsql security definer set search_path = public as $$
begin
  if not public.yonetici() then raise exception 'yetkisiz' using errcode = '42501'; end if;
  delete from public.bildirim_cihazlar where cihaz = any(coalesce(p_silinecek, '{}'));
  insert into public.bildirimler (baslik, metin, ekran, gonderilen, basarisiz) values (left(p_baslik, 80), left(p_metin, 300), left(coalesce(p_ekran, ''), 30), p_gonderilen, p_basarisiz);
end $$;
revoke execute on function public.bildirim_tokenlari() from public, anon;
revoke execute on function public.bildirim_sonuc(text, text, text, int, int, text[]) from public, anon;
grant execute on function public.bildirim_tokenlari() to authenticated;
grant execute on function public.bildirim_sonuc(text, text, text, int, int, text[]) to authenticated;
