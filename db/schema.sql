CREATE EXTENSION IF NOT EXISTS postgis;
CREATE TABLE IF NOT EXISTS demo_parcels(id text PRIMARY KEY CHECK (id ~ '^LA-[0-9]+$'), dag text NOT NULL, mouza text NOT NULL, record_ref text NOT NULL, tenure text NOT NULL, provenance text NOT NULL, boundary geometry(Polygon,4326) NOT NULL CHECK(ST_IsValid(boundary)));
CREATE INDEX IF NOT EXISTS demo_parcels_gix ON demo_parcels USING gist(boundary);
CREATE TABLE IF NOT EXISTS demo_owners(parcel_id text NOT NULL REFERENCES demo_parcels(id) ON DELETE CASCADE, alias text NOT NULL CHECK(alias LIKE 'Demo owner %'), share integer NOT NULL CHECK(share>0 AND share<=100), PRIMARY KEY(parcel_id,alias));
