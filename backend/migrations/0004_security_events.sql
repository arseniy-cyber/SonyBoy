-- V18: no raw IP, request bodies, tokens, credentials or customer data.
CREATE TABLE IF NOT EXISTS security_events (bucket INTEGER NOT NULL,event TEXT NOT NULL,route TEXT NOT NULL,actor TEXT NOT NULL,status INTEGER NOT NULL,count INTEGER NOT NULL DEFAULT 1,last_seen INTEGER NOT NULL,PRIMARY KEY(bucket,event,route,actor,status));
CREATE INDEX IF NOT EXISTS idx_security_events_recent ON security_events(last_seen DESC);
