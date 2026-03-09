-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Create Schema
CREATE SCHEMA IF NOT EXISTS findall;

-- Create Enums
CREATE TYPE findall.enum_candidate_researched_match_status AS ENUM ('matched', 'not_matched', 'partial');
CREATE TYPE findall.enum_candidate_researched_status AS ENUM ('generated', 'researching', 'done');

-- Create requests table
CREATE TABLE IF NOT EXISTS findall.requests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    query TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    match_conditions JSONB,
    match_limit INT NOT NULL DEFAULT 10,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create candidates table
CREATE TABLE IF NOT EXISTS findall.candidates (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    request_id UUID REFERENCES findall.requests(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    description TEXT,
    url TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create candidate_researches table
CREATE TABLE IF NOT EXISTS findall.candidate_researches (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    candidate_id UUID REFERENCES findall.candidates(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    url TEXT,
    description TEXT,
    match_status findall.enum_candidate_researched_match_status NOT NULL DEFAULT 'not_matched',
    status findall.enum_candidate_researched_status NOT NULL DEFAULT 'generated',
    output JSONB,
    basis JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
