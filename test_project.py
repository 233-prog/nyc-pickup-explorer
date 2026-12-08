from datetime import date
from app import load_data, select_pickups, base_counts, hourly_counts, selection_message, make_charts, make_map

data = load_data()
bases = sorted(data.Base.unique())
dates = (date(2014,4,1), date(2014,4,30))
normal = select_pickups(data, bases, 0, 23, dates)
assert len(normal) == 3000
assert base_counts(normal).Pickups.tolist() == [1204,965,572,206,53]
assert hourly_counts(normal).Pickups.sum() == 3000
bar, line = make_charts(normal)
assert len(bar.data) == 5 and len(line.data[0].x) == 24
print('PASS normal: 3,000 pickups; base counts 1,204, 965, 572, 206, 53; 24 hourly points.')
empty = select_pickups(data, [], 0, 23, dates)
assert empty.empty and selection_message([], dates, empty) == 'Select at least one dispatch base.'
print('PASS edge: zero rows; message: Select at least one dispatch base.')
night = select_pickups(data, bases, 22, 5, dates)
expected = sum([176,99,83,44,19,25,38,58])
assert len(night) == expected and set(night.Hour.unique()) == {22,23,0,1,2,3,4,5}
assert hourly_counts(night).Pickups.sum() == expected
html = make_map(night).get_root().render()
assert 'L.heatLayer' in html
print(f'PASS midnight: {len(night)} pickups; correct eight hours; heat layer generated.')
