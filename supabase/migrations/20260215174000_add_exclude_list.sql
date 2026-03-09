-- Add exclude_list column to requests table
ALTER TABLE findall.requests ADD COLUMN exclude_list JSONB DEFAULT '[]'::JSONB;
