-- If we could contact only one in five silent customers, whom should we pick?
-- Each rule uses only what was known on the date of the list. Then the next 90 days, which already happened, say how
-- good the list was. The hindsight list is the best one possible: nobody could have had it, and it sets the ceiling.
create or replace view shop.candidates as
select
    s.as_of, s.customer_id, s.orders, s.spent, s.days_silent, s.came_back,
    s.spent / s.orders                                              as average_order,
    exists (select 1 from shop.orders o
            where o.customer_id = s.customer_id
              and o.order_day >= s.as_of - 365 and o.order_day < s.as_of - 275) as bought_same_season,
    coalesce((select sum(o.amount) from shop.orders o
              where o.customer_id = s.customer_id
                and o.order_day >= s.as_of and o.order_day < s.as_of + 90), 0)  as next_amount
from shop.silent_customers s
where s.as_of in ('2010-12-01', '2011-03-01', '2011-06-01', '2011-09-01')
  and s.days_silent between 91 and 365;

create or replace view shop.ranked as
select
    c.*,
    count(*)     over (partition by as_of)                                                            as candidates,
    row_number() over (partition by as_of order by days_silent, customer_id)                          as most_recent,
    row_number() over (partition by as_of order by spent desc, customer_id)                           as most_spent,
    row_number() over (partition by as_of order by orders desc, days_silent, customer_id)             as most_orders,
    row_number() over (partition by as_of order by (orders >= 2) desc, bought_same_season desc, days_silent, customer_id) as repeat_then_season,
    row_number() over (partition by as_of order by came_back desc, next_amount desc, customer_id)     as hindsight
from shop.candidates c;

with lists as (
    select r.as_of, r.candidates, r.came_back, r.next_amount, v.rule, v.place
    from shop.ranked r
    cross join lateral (values
        ('1. most recent order', r.most_recent),
        ('2. most money spent', r.most_spent),
        ('3. most orders', r.most_orders),
        ('4. repeat buyers, same season first', r.repeat_then_season),
        ('5. hindsight', r.hindsight)) as v (rule, place)
)
select
    as_of, rule, max(candidates) as candidates,
    count(*) filter (where place <= candidates / 5)                                            as contacted,
    round(100.0 * avg(came_back::int), 1)                                                      as pct_back_all,
    round(100.0 * avg(came_back::int) filter (where place <= candidates / 5), 1)               as pct_back_list,
    round(100.0 * sum(came_back::int) filter (where place <= candidates / 5) / sum(came_back::int), 1) as pct_of_returns,
    round(100.0 * sum(next_amount) filter (where place <= candidates / 5) / sum(next_amount), 1)       as pct_of_money
from lists
group by as_of, rule
order by as_of, rule;
