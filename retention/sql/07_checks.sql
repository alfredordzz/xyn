-- Stops with an error if something that must be true is not.
do $$
begin
    -- every row dropped as repeated really is in the second extract, and the same number of times
    if exists (
        select t.invoice, t.stock_code, t.quantity, t.unit_price, t.invoiced_at
        from raw.transactions t, shop.second_extract s
        where t.row_id < s.starts_at and t.invoiced_at >= s.first_day
        except all
        select t.invoice, t.stock_code, t.quantity, t.unit_price, t.invoiced_at
        from raw.transactions t, shop.second_extract s
        where t.row_id >= s.starts_at)
    then raise exception 'a dropped row is not repeated in the second extract'; end if;

    if exists (select 1 from shop.orders where amount <= 0 or units <= 0)
    then raise exception 'an order with nothing kept'; end if;

    if exists (select 1 from shop.retention where months_later = 0 and active <> customers)
    then raise exception 'a cohort is not fully active in its first month'; end if;

    if (select sum(customers) from shop.retention where months_later = 0)
       <> (select count(distinct customer_id) from shop.orders where order_day < (select date_trunc('month', last_day) from shop.window))
    then raise exception 'cohorts do not add up to all customers'; end if;

    if exists (select 1 from shop.ranked where hindsight <= candidates / 5 and not came_back
               and as_of > '2010-12-01')
    then raise exception 'the hindsight list has customers who did not come back'; end if;
end $$;
select 'all checks passed' as result;
