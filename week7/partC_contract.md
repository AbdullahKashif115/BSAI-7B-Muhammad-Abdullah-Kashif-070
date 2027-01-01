# Task C interaction contract

Abdullah | Roll no. 070

**Default state.** The view first shows all 33 routes with usable punctuality,
alongside their boardings summed by mode, so the reader sees the route-level
relationship and the mode-level context without making a selection.

**Controls.** Drag a rectangle in the left scatter plot to select routes by
crowding index and punctuality. The right panel updates to the selected routes'
boardings by mode; the selection is inclusive, and no filter changes the
underlying rows. The **Reset selection** button restores all routes. The
control is resettable and cannot strand the reader in a filtered state.

**Wrong conclusion to prevent.** A reader could sum the mode bars for selected
routes and treat that as a district or network total. It is not: routes can
serve several districts, and the raw route table has a 3.096x
district-attribution overlap. The contract therefore aggregates only route
boardings for the selected routes and explicitly labels the unit as
**route boardings**; it never presents those totals as federation totals or
district totals.
