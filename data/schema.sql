-- Core entities for Phase-1
create table if not exists projects(
  id uuid primary key default gen_random_uuid(),
  name text not null,
  domain text,
  brief text,
  tech_stack text,
  figma_url text,
  app_url text,
  credentials_enc text,  -- encrypted blob (mask in UI)
  compliances text,
  created_at timestamptz default now(),
  updated_at timestamptz default now()
);

create table if not exists requirements(
  id uuid primary key default gen_random_uuid(),
  project_id uuid references projects(id) on delete cascade,
  external_id text, -- Jira/ADO id (future)
  title text not null,
  description text,
  version int default 1,
  metadata jsonb default '{}'::jsonb,
  created_at timestamptz default now(),
  updated_at timestamptz default now()
);

create table if not exists requirement_versions(
  id uuid primary key default gen_random_uuid(),
  requirement_id uuid references requirements(id) on delete cascade,
  version int not null,
  description text,
  metadata jsonb default '{}'::jsonb,
  created_at timestamptz default now()
);

create table if not exists test_cases(
  id uuid primary key default gen_random_uuid(),
  project_id uuid references projects(id) on delete cascade,
  requirement_id uuid references requirements(id) on delete set null,
  title text not null,
  type text, -- functional/api/mobile/ui/nonfunctional
  priority text, -- P0/P1/P2
  severity text,
  steps jsonb default '[]'::jsonb,
  data_sets jsonb default '[]'::jsonb,
  expected jsonb default '[]'::jsonb,
  tags text[] default '{}',
  created_at timestamptz default now(),
  updated_at timestamptz default now()
);

create table if not exists defects(
  id uuid primary key default gen_random_uuid(),
  project_id uuid references projects(id) on delete cascade,
  external_id text, -- Jira/ADO id (future)
  title text,
  description text,
  priority text,
  severity text,
  status text,
  module text,
  category text, -- functional/ui/nonfunctional
  created_at timestamptz default now(),
  updated_at timestamptz default now()
);

create table if not exists traces(
  id uuid primary key default gen_random_uuid(),
  requirement_id uuid references requirements(id) on delete cascade,
  test_case_id uuid references test_cases(id) on delete cascade,
  defect_id uuid references defects(id) on delete set null,
  created_at timestamptz default now()
);
