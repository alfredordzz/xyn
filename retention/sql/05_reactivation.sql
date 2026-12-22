-- Reactivation: on the first day of each month, take the customers who have been silent and see who orders in the next
-- 90 days with nobody trying to win them back. That is the baseline any campaign has to beat.
create or replace view shop.silent_customers as
with snapshots as (
    select generate_series(date '2010-12-01', (select last_day - 89 from shop.window), interval '1 month')::date as as_of
), last_orders as (
    select s.as_of, o.customer_id,
           max(o.order_day) as last_day, count(*) as orders, sum(o.amount) as spent
    from snapshots s
    join shop.orders o on o.order_day < s.as_of
    group by s.as_of, o.customer_id
)
select
    l.*,
    l.as_of - l.last_day as days_silent,
    case when l.as_of - l.last_day <= 90  then '1. up to 90 days'
         when l.as_of - l.last_day <= 180 then '2. 91 to 180 days'
         when l.as_of - l.last_day <= 270 then '3. 181 to 270 days'
         else                                  '4. more than 270 days' end as silence,
    exists (select 1 from shop.orders o
            where o.customer_id = l.customer_id and o.order_day >= l.as_of and o.order_day < l.as_of + 90) as came_back
from last_orders l;

select silence, count(*) as snapshots, count(distinct customer_id) as customers,
       round(100.0 * avg(came_back::int), 1) as pct_came_back
from shop.silent_customers
group by silence
order by silence;

-- The same, split by one earlier order or more
select silence,
       round(100.0 * avg(came_back::int) filter (where orders = 1), 1)              as pct_one_order,
       round(100.0 * avg(came_back::int) filter (where orders between 2 and 4), 1)  as pct_2_to_4,
       round(100.0 * avg(came_back::int) filter (where orders >= 5), 1)             as pct_5_or_more
from shop.silent_customers
group by silence
order by silence;
