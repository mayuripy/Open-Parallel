-- Make match_status nullable
ALTER TABLE findall.candidate_researches ALTER COLUMN match_status DROP NOT NULL;
ALTER TABLE findall.candidate_researches ALTER COLUMN match_status DROP DEFAULT;
