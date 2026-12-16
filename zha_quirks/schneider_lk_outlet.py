"""Schneider Electric LK FUGA Wiser wall socket outlet: fix power 1000x too high.

Applies to:
- LK FUGA Wiser wireless socket outlet (model "LK/OUTLET/1"), endpoint 6

The outlet reports Metering instantaneous_demand in W, but its unit_of_measure
attribute says kW (0). ZHA therefore multiplies by 1000, so a 3.6 W lamp shows
as 3600 W. Energy (summation_delivered), voltage and current are correct.

zha-quirks already has this fix for the Schneider-branded "SOCKET/OUTLET/1"
and "SOCKET/OUTLET/2" (zhaquirks.schneiderelectric.outlet.SEMeteringCluster),
but not for the LK-branded model. This quirk applies the same fix to it and
only touches the Metering cluster.

Old recorder history and long-term statistics keep the wrong values.
"""

from zigpy.zcl.clusters.smartenergy import Metering

from zhaquirks.builder import QuirkBuilder
from zhaquirks.clusters import CustomCluster
from zhaquirks.schneiderelectric import SE_MANUF_NAME


class LKMeteringCluster(CustomCluster, Metering):
    """Metering cluster that divides instantaneous demand by 1000."""

    def _update_attribute(self, attrid, value):
        if attrid == self.AttributeDefs.instantaneous_demand.id and value is not None:
            value = value / 1000
        super()._update_attribute(attrid, value)


(
    QuirkBuilder(SE_MANUF_NAME, "LK/OUTLET/1")
    .applies_to(SE_MANUF_NAME, "LK/OUTLET/2")
    .replaces(LKMeteringCluster, endpoint_id=6)
    .add_to_registry()
)
