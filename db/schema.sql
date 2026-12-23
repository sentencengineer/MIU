-- MIU sosyal: hesap, arkadaşlık, engel, kişisel mesaj, şikayet. Tablolara doğrudan erişim yok; her şey miu_* fonksiyonlarından geçer.
create table public.profiles(
  id uuid primary key references auth.users(id) on delete cascade,
  code text not null unique check (code ~ '^[a-z0-9]{4}$'),
  name text not null check (char_length(name) between 1 and 12),
  look jsonb not null default '{}',
  party text,
  seen_at timestamptz not null default now(),
  created_at timestamptz not null default now());
create table public.friendships(
  a uuid not null references public.profiles(id) on delete cascade,
  b uuid not null references public.profiles(id) on delete cascade,
  requester uuid not null,
  accepted boolean not null default false,
  created_at timestamptz not null default now(),
  primary key(a,b), check (a<b));
create index friendships_b on public.friendships(b);
create table public.blocks(
  blocker uuid not null references public.profiles(id) on delete cascade,
  blocked uuid not null references public.profiles(id) on delete cascade,
  primary key(blocker,blocked));
create index blocks_blocked on public.blocks(blocked);
create table public.messages(
  id bigint generated always as identity primary key,
  sender uuid not null references public.profiles(id) on delete cascade,
  recipient uuid not null references public.profiles(id) on delete cascade,
  body text not null check (char_length(body) between 1 and 300),
  created_at timestamptz not null default now(),
  read_at timestamptz);
create index messages_pair on public.messages(least(sender,recipient),greatest(sender,recipient),id);
create index messages_unread on public.messages(recipient) where read_at is null;
create index messages_sender on public.messages(sender,created_at);
create table public.reports(
  id bigint generated always as identity primary key,
  reporter uuid references public.profiles(id) on delete set null,
  target uuid references public.profiles(id) on delete set null,
  target_name text,
  reason text not null,
  evidence jsonb not null default '[]',
  created_at timestamptz not null default now());
create index reports_reporter on public.reports(reporter);
create index reports_target on public.reports(target);
alter table public.profiles enable row level security;
alter table public.friendships enable row level security;
alter table public.blocks enable row level security;
alter table public.messages enable row level security;
alter table public.reports enable row level security;
revoke all on public.profiles, public.friendships, public.blocks, public.messages, public.reports from anon, authenticated;

create function public.miu_uid() returns uuid language plpgsql stable security definer set search_path='' as $$
declare u uuid := auth.uid();
begin
  if u is null or not exists(select 1 from public.profiles where id=u) then raise exception 'no_profile'; end if;
  return u;
end $$;

create function public.miu_me(p_name text, p_code text default null, p_look jsonb default '{}') returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := auth.uid(); n text := left(btrim(regexp_replace(coalesce(p_name,''),'[[:cntrl:]<>]','','g')),12);
  l jsonb := jsonb_build_object('look',left(p_look->>'look',16),'head',left(p_look->>'head',16),'neck',left(p_look->>'neck',16));
  c text; abc constant text := 'abcdefghjkmnpqrstuvwxyz23456789'; i int;
begin
  if u is null then raise exception 'no_session'; end if;
  if n='' then raise exception 'bad_name'; end if;
  update public.profiles set name=n, look=l, seen_at=now() where id=u returning code into c;
  if c is not null then return jsonb_build_object('id',u,'code',c); end if;
  c := lower(coalesce(p_code,''));
  for i in 1..40 loop
    if c ~ '^[a-z0-9]{4}$' then
      begin
        insert into public.profiles(id,code,name,look) values(u,c,n,l);
        return jsonb_build_object('id',u,'code',c);
      exception when unique_violation then
        if exists(select 1 from public.profiles where id=u) then
          select code into c from public.profiles where id=u;
          return jsonb_build_object('id',u,'code',c);
        end if;
      end;
    end if;
    select string_agg(substr(abc,1+floor(random()*31)::int,1),'') into c from generate_series(1,4);
  end loop;
  raise exception 'no_code';
end $$;

create function public.miu_sync(p_party text default null) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := public.miu_uid(); r jsonb;
begin
  update public.profiles set seen_at=now(), party=case when p_party ~ '^[a-z0-9]{4}$' then p_party end where id=u;
  with rel as (select case when a=u then b else a end other, accepted, requester from public.friendships where a=u or b=u),
  x as (select rel.accepted, rel.requester=u mine, p.id, p.name, p.code, p.look, p.seen_at > now()-interval '45 seconds' online, p.party
        from rel join public.profiles p on p.id=rel.other)
  select jsonb_build_object(
    'friends', coalesce((select jsonb_agg(jsonb_build_object('id',id,'name',name,'code',code,'look',look,'online',online,'party',case when online then party end,
        'unread',(select count(*) from public.messages m where m.recipient=u and m.sender=x.id and m.read_at is null)) order by online desc, name) from x where accepted),'[]'),
    'incoming', coalesce((select jsonb_agg(jsonb_build_object('id',id,'name',name,'code',code,'look',look)) from x where not accepted and not mine),'[]'),
    'outgoing', coalesce((select jsonb_agg(jsonb_build_object('id',id,'name',name,'code',code,'look',look)) from x where not accepted and mine),'[]'),
    'blocked', coalesce((select jsonb_agg(jsonb_build_object('id',p.id,'name',p.name,'code',p.code,'look',p.look)) from public.blocks k join public.profiles p on p.id=k.blocked where k.blocker=u),'[]'))
  into r;
  return r;
end $$;

create function public.miu_peek(p_code text default null, p_id uuid default null) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := public.miu_uid(); p public.profiles; f public.friendships; rel text := 'none';
begin
  if p_id is not null then select * into p from public.profiles where id=p_id;
  else select * into p from public.profiles where code=lower(p_code); end if;
  if p.id is null then return null; end if;
  select * into f from public.friendships where a=least(u,p.id) and b=greatest(u,p.id);
  if p.id=u then rel := 'self';
  elsif exists(select 1 from public.blocks where blocker=u and blocked=p.id) then rel := 'blocked';
  elsif f.a is not null then rel := case when f.accepted then 'friend' when f.requester=u then 'out' else 'in' end;
  end if;
  return jsonb_build_object('id',p.id,'name',p.name,'code',p.code,'look',p.look,'rel',rel);
end $$;

create function public.miu_add(p_code text default null, p_id uuid default null) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := public.miu_uid(); t uuid; f public.friendships;
begin
  if p_id is not null then select id into t from public.profiles where id=p_id;
  else select id into t from public.profiles where code=lower(btrim(p_code)); end if;
  if t is null then return '"notfound"'; end if;
  if t=u then return '"self"'; end if;
  if exists(select 1 from public.blocks where blocker=u and blocked=t) then return '"youblocked"'; end if;
  if exists(select 1 from public.blocks where blocker=t and blocked=u) then return '"sent"'; end if;
  select * into f from public.friendships where a=least(u,t) and b=greatest(u,t);
  if f.a is not null then
    if f.accepted then return '"already"'; end if;
    if f.requester=u then return '"sent"'; end if;
    update public.friendships set accepted=true where a=f.a and b=f.b;
    return '"accepted"';
  end if;
  if (select count(*) from public.friendships where requester=u and not accepted) >= 30 then return '"limit"'; end if;
  insert into public.friendships(a,b,requester) values(least(u,t),greatest(u,t),u) on conflict do nothing;
  return '"sent"';
end $$;

create function public.miu_respond(p_id uuid, p_ok boolean) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := public.miu_uid();
begin
  if p_ok then update public.friendships set accepted=true where a=least(u,p_id) and b=greatest(u,p_id) and requester=p_id;
  else delete from public.friendships where a=least(u,p_id) and b=greatest(u,p_id) and requester=p_id and not accepted; end if;
  return 'true';
end $$;

create function public.miu_remove(p_id uuid) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := public.miu_uid();
begin
  delete from public.friendships where a=least(u,p_id) and b=greatest(u,p_id);
  return 'true';
end $$;

create function public.miu_block(p_id uuid, p_on boolean) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := public.miu_uid();
begin
  if p_on then
    if p_id=u then return 'false'; end if;
    insert into public.blocks(blocker,blocked) values(u,p_id) on conflict do nothing;
    delete from public.friendships where a=least(u,p_id) and b=greatest(u,p_id);
  else delete from public.blocks where blocker=u and blocked=p_id; end if;
  return 'true';
end $$;

create function public.miu_send(p_to uuid, p_body text) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := public.miu_uid(); t text := left(btrim(coalesce(p_body,'')),300); m public.messages;
begin
  if t='' then raise exception 'empty'; end if;
  if not exists(select 1 from public.friendships where a=least(u,p_to) and b=greatest(u,p_to) and accepted) then raise exception 'not_friends'; end if;
  if (select count(*) from public.messages where sender=u and created_at > now()-interval '30 seconds') >= 20 then raise exception 'slow_down'; end if;
  insert into public.messages(sender,recipient,body) values(u,p_to,t) returning * into m;
  return jsonb_build_object('id',m.id,'me',true,'body',m.body,'at',m.created_at);
end $$;

create function public.miu_thread(p_with uuid, p_after bigint default 0) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := public.miu_uid(); r jsonb;
begin
  if not exists(select 1 from public.friendships where a=least(u,p_with) and b=greatest(u,p_with) and accepted) then raise exception 'not_friends'; end if;
  update public.messages set read_at=now() where recipient=u and sender=p_with and read_at is null;
  select coalesce(jsonb_agg(jsonb_build_object('id',id,'me',sender=u,'body',body,'at',created_at) order by id),'[]') into r from (
    select * from public.messages where least(sender,recipient)=least(u,p_with) and greatest(sender,recipient)=greatest(u,p_with) and id>coalesce(p_after,0)
    order by id desc limit 100) s;
  return r;
end $$;

create function public.miu_report(p_id uuid, p_reason text) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := public.miu_uid();
begin
  if (select count(*) from public.reports where reporter=u and created_at > now()-interval '1 day') >= 10 then return 'false'; end if;
  insert into public.reports(reporter,target,target_name,reason,evidence)
  select u, p.id, p.name, left(coalesce(p_reason,''),60),
    coalesce((select jsonb_agg(jsonb_build_object('body',body,'at',created_at) order by id) from (
      select * from public.messages where sender=p.id and recipient=u order by id desc limit 20) s),'[]')
  from public.profiles p where p.id=p_id and p.id<>u;
  return to_jsonb(found);
end $$;

create function public.miu_delete() returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := auth.uid();
begin
  if u is null then raise exception 'no_session'; end if;
  delete from auth.users where id=u;
  return 'true';
end $$;

revoke execute on function public.miu_uid(), public.miu_me(text,text,jsonb), public.miu_sync(text), public.miu_peek(text,uuid), public.miu_add(text,uuid),
  public.miu_respond(uuid,boolean), public.miu_remove(uuid), public.miu_block(uuid,boolean), public.miu_send(uuid,text), public.miu_thread(uuid,bigint),
  public.miu_report(uuid,text), public.miu_delete() from public, anon, authenticated;
grant execute on function public.miu_me(text,text,jsonb), public.miu_sync(text), public.miu_peek(text,uuid), public.miu_add(text,uuid),
  public.miu_respond(uuid,boolean), public.miu_remove(uuid), public.miu_block(uuid,boolean), public.miu_send(uuid,text), public.miu_thread(uuid,bigint),
  public.miu_report(uuid,text), public.miu_delete() to authenticated;
