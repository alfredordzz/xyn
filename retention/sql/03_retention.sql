-- Of the customers whose first order was in a given month, how many ordered again N months later?
-- Only complete months count. December 2011 stops on the 9th, so it is left out instead of looking like a collapse.
create or replace view shop.retention as
with cohorts as (
    select customer_id, date_trunc('month', order_day)::date as cohort
    from shop.orders
    where order_number = 1
), months as (
    select generate_series(
        (select date_trunc('month', first_day) from shop.window),
        (select date_trunc('month', last_day + 1) - interval '1 month' from shop.window),
        interval '1 month')::date as month
), active as (
    select distinct customer_id, date_trunc('month', order_day)::date as month
    from shop.orders
), sizes as (
    select cohort, count(*) as customers from cohorts group by cohort
)
select
    s.cohort,
    s.customers,
    (extract(year from age(m.month, s.cohort)) * 12 + extract(month from age(m.month, s.cohort)))::int as months_later,
    count(a.customer_id)                                         as active,
    round(100.0 * count(a.customer_id) / s.customers, 1)         as pct_active
from sizes s
join months m on m.month >= s.cohort
join cohorts c on c.cohort = s.cohort
left join active a on a.customer_id = c.customer_id and a.month = m.month
group by s.cohort, s.customers, m.month;

select cohort, customers,
       max(pct_active) filter (where months_later = 1)  as m1,
       max(pct_active) filter (where months_later = 2)  as m2,
       max(pct_active) filter (where months_later = 3)  as m3,
       max(pct_active) filter (where months_later = 6)  as m6,
       max(pct_active) filter (where months_later = 9)  as m9,
       max(pct_active) filter (where months_later = 12) as m12
from shop.retention
group by cohort, customers
order by cohort;
