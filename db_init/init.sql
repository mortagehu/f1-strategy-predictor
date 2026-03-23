-- Engedélyezzük a TimescaleDB kiterjesztést
CREATE EXTENSION IF NOT EXISTS timescaledb;

-- 1. Versenyek (Sessions) tábla
CREATE TABLE IF NOT EXISTS sessions (
    session_key INT PRIMARY KEY,
    circuit_short_name VARCHAR(255),
    session_type VARCHAR(50)
);

-- 2. Pilóták (Drivers) tábla
CREATE TABLE IF NOT EXISTS drivers (
    session_key INT,
    driver_number INT,
    name_acronym VARCHAR(10),
    team_name VARCHAR(255),
    PRIMARY KEY (session_key, driver_number)
);

-- 3. Köridők (Laps) tábla - Ez lesz az idősoros táblánk (Hypertable)
CREATE TABLE IF NOT EXISTS laps (
    time TIMESTAMP NOT NULL,
    session_key INT,
    driver_number INT,
    lap_number INT,
    lap_duration FLOAT,
    is_pit_out_lap BOOLEAN
);

-- Átalakítjuk a laps táblát TimescaleDB hypertáblává a 'time' oszlop alapján
SELECT create_hypertable('laps', 'time', if_not_exists => TRUE);

-- 4. Gumistratégia (Stints) tábla
CREATE TABLE IF NOT EXISTS stints (
    session_key INT,
    driver_number INT,
    stint_number INT,
    compound VARCHAR(50),
    tyre_age_at_start INT,
    lap_start INT,
    PRIMARY KEY (session_key, driver_number, stint_number)
);