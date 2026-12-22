CREATE TABLE IF NOT EXISTS contact_centre (
    line_of_business        VARCHAR(200)    NOT NULL,
    month                   DATE            NOT NULL,
    year                    DATE            NOT NULL,
    calls                   INTEGER         NOT NULL CHECK (calls >= 0),
    avg_wait_min            NUMERIC(8,2),
    PRIMARY KEY (month, line_of_business)
);