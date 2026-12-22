"""report.pdf, with every number taken from results.json. python3 report.py, after charts.py."""
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
R = json.loads((HERE / "results.json").read_text())
A, B, D, X = R["activation"], R["benchmark"], R["data"], R["experiment"]
M, G = B["rules"], B["gaps"]
f = lambda x, d=0: f"{x:,.{d}f}"
low, high = A["by_products"][0], A["by_products"][-1]
odds = R["activation_model"]["doubling the products"]
season = G["season rule minus most orders, pct back"]
model, money = G["model minus season rule, pct back"], G["most spent minus season rule, pct of money"]
svg = lambda n: (HERE / f"charts/{n}.svg").read_text().split("?>", 1)[-1].split("]>")[-1].split('"http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">')[-1]

html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Who comes back?</title><style>
@page{{size:Letter;margin:.6in .85in}}body{{font:10.5pt/1.38 "Liberation Sans",sans-serif;color:#191919;margin:0}}h1{{font-size:21pt;margin:0 0 2px}}
h2{{font-size:13pt;margin:16px 0 5px;break-after:avoid}}p{{margin:0 0 8px}}.s{{color:#666;margin-bottom:14px}}ul{{margin:0 0 8px;padding-left:18px}}li{{margin-bottom:5px}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:22px}}svg{{width:100%;height:auto}}.c{{font-weight:bold;font-size:10pt;margin:0 0 2px}}figure{{margin:6px 0 10px;break-inside:avoid}}.n{{color:#666;font-size:9pt}}
</style></head><body>
<h1>Who comes back?</h1><p class="s">Retention at an online gift shop in the UK, December 2009 to December 2011. Alfredo Rodríguez Villarreal, December 2026.</p>
<p><b>Many silent customers come back without anyone asking.</b> Of those who had not ordered for 91 to 365 days, {f(B['random'])}% ordered again in the next 90 days, and {f(X['all_candidates']['base'])}% did in the autumn. A win-back campaign that reports "a third of them returned" may have changed nothing.</p>
<ul>
<li><b>If the shop can contact only one in five, it should pick the ones who had spent the most.</b> That list held {f(M['Most money spent']['pct_of_money'])}% of the money silent customers went on to spend. The usual choice, the most recent buyers, held {f(M['Most recent order']['pct_of_money'])}%.</li>
<li><b>A first order with more variety is followed by a second one more often:</b> {f(high['pct'])}% within 90 days for the widest quarter of baskets, {f(low['pct'])}% for the narrowest.</li>
<li><b>Next step: a test where half of the silent customers, chosen at random, are not contacted.</b> This data cannot say whom a message would persuade. That test can.</li>
</ul>
<h2>Whom to contact</h2>
<p>On three dates in 2011, each rule picked one in five of the silent customers using only what was known that day. The next 90 days then showed how good each list was. The hindsight list is the best anyone could have made knowing the future, so it marks the ceiling.</p>
<figure><p class="c">Past spending finds the money; a statistical model does not do better</p>{svg('4_benchmark')}</figure>
<p>To find the most <i>people</i> who return, instead of the most money, repeat buyers who had ordered in the same season a year before were the best simple list: {f(M['Repeat buyers, same season first']['pct_back'])}% of them came back. Ranking by number of orders is almost as good; the difference is between {f(season['low'], 1)} and {f(season['high'], 1)} points, so it could be zero. A logistic model trained on earlier dates gained about one point, between {f(model['low'], 1)} and {f(model['high'], 1)}. It is not worth maintaining.</p>
<div class="two">
<figure><p class="c">One earlier order says little; five say a lot</p>{svg('3_silent')}<p class="n">Percent who ordered in the 90 days after 1 September 2011.</p></figure>
<figure><p class="c">Wider first baskets, more second orders</p>{svg('2_activation')}<p class="n">Percent with a second order within 90 days. {f(A['all']['n'])} new customers in four equal groups; lines are 95% intervals.</p></figure>
</div>
<h2>The first order</h2>
<p>Of {f(A['all']['n'])} new customers, {f(A['all']['pct'])}% ordered again within 90 days. Bigger customers buy more products and also return more, so the comparison was repeated holding the amount spent, the country and the quarter equal. Variety still counts: twice as many products goes with {f(100 * (odds['odds'] - 1))}% higher odds of a second order (95% interval {f(100 * (odds['low'] - 1))}% to {f(100 * (odds['high'] - 1))}%). This is a pattern, not proof that showing people more products would bring them back.</p>
<h2>The test I would run</h2>
<p>Take all {f(2 * X['all_candidates']['per_group'])} silent customers, contact a random half, and compare how many order in 90 days. With that size, the test reliably detects an improvement of {f(X['all_candidates']['detects_points'], 1)} points or more. Testing only on the best list, with {f(X['list_only']['per_group'])} people per side, would detect nothing smaller than {f(X['list_only']['detects_points'])} points. Decide before starting what gain pays for the campaign; if it is under {f(X['all_candidates']['detects_points'], 1)} points, wait until more customers can be included.</p>
<h2>Retention by month</h2>
<figure><p class="c">Customers who first bought in November return the next November</p><div style="width:82%">{svg('1_retention')}</div><p class="n">Percent of each month's new customers (number in brackets) who ordered in each later month.</p></figure>
<p>The first row looks better than the rest because it is not made of new customers: the data starts there, so it includes people who already bought before. That is why the analysis of first orders starts in June 2010.</p>
<h2>The data, and what it cannot say</h2>
<ul>
<li><b>Repeated days.</b> The public file joins two yearly extracts that both contain 1 to 9 December 2010. {f(D['repeated_rows'])} of its {f(D['raw_rows'])} rows are repeated and were removed. Left in, they inflate that month's sales.</li>
<li><b>Orders.</b> An order is what one customer bought and kept in one day. Cancellations were matched to earlier purchases; postage, fees and manual adjustments are not products.</li>
<li><b>No customer number.</b> {f(D['pct_amount_no_customer'])}% of sales do not say who bought, and are left out.</li>
<li><b>Other shops.</b> Many of these customers are wholesalers, and the data is 15 years old. The method carries over to another shop; the percentages do not.</li>
<li><b>One more caution.</b> The same-season rule was suggested by this same data, so its result may be a little optimistic.</li>
</ul>
<p class="n">Data: Chen, D. (2012), Online Retail II, UCI Machine Learning Repository, doi.org/10.24432/C5CG6D, CC BY 4.0. The analysis was directed by the author, with code written with Claude Code. The main counts were computed twice, in SQL and in pandas, and agree.</p>
</body></html>"""
(HERE / "data/report.html").write_text(html)
with sync_playwright() as p:
    try:
        b = p.chromium.launch()
    except Exception:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    g = b.new_page()
    g.goto((HERE / "data/report.html").as_uri())
    g.pdf(path=str(HERE / "report.pdf"), prefer_css_page_size=True, print_background=True)
    b.close()
