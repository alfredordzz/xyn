-- Raw data exactly as published. Run from the project folder: psql -d retention -f sql/01_load.sql
drop schema if exists raw cascade;
create schema raw;

create table raw.transactions (
    row_id       integer primary key,
    invoice      text not null,
    stock_code   text not null,
    description  text,
    quantity     integer not null,
    invoiced_at  timestamp not null,
    unit_price   numeric(12, 4) not null,
    customer_id  integer,
    country      text not null
);

\copy raw.transactions from 'data/transactions.csv' with (format csv, header true)
analyze raw.transactions;
