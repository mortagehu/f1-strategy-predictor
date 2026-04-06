
CREATE EXTENSION IF NOT EXISTS timescaledb;


CREATE TABLE IF NOT EXISTS sessions (
    session_key INT PRIMARY KEY,
    circuit_short_name VARCHAR(255),
    session_type VARCHAR(50)
);


CREATE TABLE IF NOT EXISTS drivers (
    session_key INT,
    driver_number INT,
    name_acronym VARCHAR(10),
    team_name VARCHAR(255),
    PRIMARY KEY (session_key, driver_number)
);


CREATE TABLE IF NOT EXISTS laps (
    time TIMESTAMP NOT NULL,
    session_key INT,
    driver_number INT,
    lap_number INT,
    lap_duration FLOAT,
    is_pit_out_lap BOOLEAN
);


SELECT create_hypertable('laps', 'time', if_not_exists => TRUE);


CREATE TABLE IF NOT EXISTS stints (
    session_key INT,
    driver_number INT,
    stint_number INT,
    compound VARCHAR(50),
    tyre_age_at_start INT,
    lap_start INT,
    PRIMARY KEY (session_key, driver_number, stint_number)
);
