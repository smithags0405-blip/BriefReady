
-- BriefReady: Analysis Versioning Migration
-- Migration: 001_add_analysis_versioning
-- Tested on: pre-version-migration-backup
-- Purpose: Allow multiple analysis versions per client request.

BEGIN;

-- Add version number to existing analysis records.
ALTER TABLE public.analysis_results
ADD COLUMN version_number INTEGER;

-- Assign Version 1 to all existing records.
UPDATE public.analysis_results
SET version_number = 1;

-- Make version number mandatory.
ALTER TABLE public.analysis_results
ALTER COLUMN version_number SET NOT NULL;

-- Remove the old restriction allowing only one analysis per request.
ALTER TABLE public.analysis_results
DROP CONSTRAINT analysis_results_request_id_key;

-- Allow multiple versions while preventing duplicate versions
-- for the same client request.
ALTER TABLE public.analysis_results
ADD CONSTRAINT uq_analysis_request_version
UNIQUE (request_id, version_number);

COMMIT;
