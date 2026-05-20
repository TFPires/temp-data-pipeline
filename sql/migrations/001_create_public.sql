CREATE TABLE IF NOT EXISTS public.oauth_tokens (
    id SERIAL PRIMARY KEY,
    provider_name VARCHAR(255) UNIQUE NOT NULL,
    payload JSONB NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);