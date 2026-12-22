-- Activation: does a new customer place a second order within 90 days?
-- "New" needs care. The data starts in December 2009, so early "first orders" are often from customers who already
-- bought before. A first order counts as new from 1 June 2010 on: nothing from that customer in at least six months.
-- And 90 days must fit before the data ends, or the answer is not known yet.
create or replace view shop.new_customers as
select
    o.customer_id,
    o.order_day                                       as first_day,
    date_trunc('quarter', o.order_day)::date          as quarter,
    o.amount                                          as first_amount,
    o.products                                        as first_products,
    o.country = 'United Kingdom'                      as is_uk,
    extract(month from o.order_day) in (10, 11, 12)   as before_christmas,
    o.next_day - o.order_day                          as days_to_second,
    coalesce(o.next_day - o.order_day <= 90, false)   as activated
from shop.orders o
cross join shop.window w
where o.order_number = 1
  and o.order_day >= date '2010-06-01'
  and o.order_day + 90 <= w.last_day;

-- By quarter of the first order
select quarter, count(*) as new_customers, count(*) filter (where activated) as activated,
       round(100.0 * avg(activated::int), 1) as pct_activated,
       percentile_cont(0.5) within group (order by days_to_second) filter (where activated) as median_days
from shop.new_customers
group by quarter
order by quarter;

-- By number of different products in the first order, in four groups of equal size
with grouped as (
    select *, ntile(4) over (order by first_products, customer_id) as product_group from shop.new_customers
)
select product_group, min(first_products) as from_products, max(first_products) as to_products, count(*) as new_customers,
       round(100.0 * avg(activated::int), 1) as pct_activated
from grouped
group by product_group
order by product_group;

-- By size of the first order
with grouped as (
    select *, ntile(4) over (order by first_amount, customer_id) as amount_group from shop.new_customers
)
select amount_group, round(min(first_amount)) as from_gbp, round(max(first_amount)) as to_gbp, count(*) as new_customers,
       round(100.0 * avg(activated::int), 1) as pct_activated
from grouped
group by amount_group
order by amount_group;
