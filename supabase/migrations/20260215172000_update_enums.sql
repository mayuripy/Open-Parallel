-- Add new values to enum_candidate_researched_status
ALTER TYPE findall.enum_candidate_researched_status ADD VALUE IF NOT EXISTS 'failed';
ALTER TYPE findall.enum_candidate_researched_status ADD VALUE IF NOT EXISTS 'skipped';
