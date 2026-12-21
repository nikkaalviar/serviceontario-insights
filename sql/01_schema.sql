CREATE TABLE IF NOT EXISTS contact_centre (
    month                   DATE            NOT NULL,
    line_of_business        VARCHAR(200)    NOT NULL,
    calls                   INTEGER         NOT NULL CHECK (calls >= 0),
    avg_wait_mmin           NUMERIC(8,2),
    PRIMARY KEY (month, line_of_business)
);