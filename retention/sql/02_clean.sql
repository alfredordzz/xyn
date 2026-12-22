-- From raw lines to orders. Every rule about the data lives in this file.
drop schema if exists shop cascade;
create schema shop;

-- 1. The file joins two yearly extracts, and both contain 1 to 9 December 2010. The second starts where the clock
--    jumps back. Rows of the first extract from that date on are repeated in the second, so they are dropped.
-- 2. Postage, fees, vouchers, manual adjustments and tests are not products. Product codes start with five digits,
--    or with DCGS and digits.
create table shop.second_extract as
select min(row_id) as starts_at, min(invoiced_at)::date as first_day
from (select row_id, invoiced_at, lag(invoiced_at) over (order by row_id) as previous from raw.transactions) t
where invoiced_at < previous - interval '1 day';

create table shop.lines as
select
    t.row_id,
    t.invoice,
    upper(t.stock_code)                      as stock_code,
    t.customer_id,
    t.country,
    t.invoiced_at,
    t.invoiced_at::date                      as day,
    t.quantity,
    t.unit_price,
    t.quantity * t.unit_price                as amount,
    t.invoice like 'C%'                      as is_cancellation
from raw.transactions t
cross join shop.second_extract s
where not (t.row_id < s.starts_at and t.invoiced_at >= s.first_day)
  and t.stock_code ~ '^([0-9]{5}|DCGS[0-9]+)'
  and t.unit_price > 0
  and (t.quantity > 0) <> (t.invoice like 'C%');

create index on shop.lines (customer_id, stock_code);

-- 3. A cancellation has its own invoice and does not say which one it cancels. It is matched to the latest earlier
--    purchase by the same customer of the same product, of at least that quantity.
create table shop.returned as
select purchase_id, sum(quantity) as quantity
from (
    select
        c.row_id,
        -c.quantity as quantity,
        (select p.row_id
         from shop.lines p
         where p.customer_id = c.customer_id and p.stock_code = c.stock_code
           and not p.is_cancellation
           and p.invoiced_at <= c.invoiced_at
           and p.quantity >= -c.quantity
         order by p.invoiced_at desc, p.row_id desc
         limit 1) as purchase_id
    from shop.lines c
    where c.is_cancellation and c.customer_id is not null
) matched
where purchase_id is not null
group by purchase_id;

-- 4. An order is everything a customer kept from one day. Lines without a customer cannot tell who came back.
create table shop.orders as
with kept as (
    select l.*, l.quantity - coalesce(r.quantity, 0) as kept
    from shop.lines l
    left join shop.returned r on r.purchase_id = l.row_id
    where not l.is_cancellation and l.customer_id is not null
)
select
    customer_id,
    day                                                        as order_day,
    sum(kept * unit_price)                                     as amount,
    count(distinct stock_code)                                 as products,
    sum(kept)                                                  as units,
    min(country)                                               as country,
    row_number() over (partition by customer_id order by day)  as order_number,
    lag(day)  over (partition by customer_id order by day)     as previous_day,
    lead(day) over (partition by customer_id order by day)     as next_day
from kept
where kept > 0
group by customer_id, day;

alter table shop.orders add primary key (customer_id, order_day);

-- The last day with data: what happens after it is unknown, not zero.
create view shop.window as
select min(day) as first_day, max(day) as last_day from shop.lines;

analyze;
