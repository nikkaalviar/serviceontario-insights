DROP TABLE IF EXISTS contact_centre;

CREATE TABLE IF NOT EXISTS contact_centre (
    line_of_business        VARCHAR(200)    NOT NULL,
    month                   VARCHAR(3)      NOT NULL,
    year                    INTEGER         NOT NULL,
    calls                   INTEGER         NOT NULL CHECK (calls >= 0),
    avg_wait_min            NUMERIC(8,2),
    PRIMARY KEY (line_of_business, YEAR, MONTH)
);