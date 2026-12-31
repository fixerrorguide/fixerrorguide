#!/usr/bin/env python3
"""FixErrorGuide static site generator — phase 1.
Data verified against manufacturer documentation and cross-checked references (2026-11-26).
Each code page: meaning, causes ranked, safe checks, repair cost, when to call a pro."""
import json, os, html, shutil

OUT = os.path.join(os.path.dirname(__file__), "public")
SITE_BASE = "https://fixerrorguide.com"  # domain live since 2026-12-02
os.makedirs(OUT, exist_ok=True)

CODES = [
 # ---------------- LG WASHER ----------------
 dict(brand="LG", appliance="Washer", code="OE", slug="lg-washer-oe-error",
   meaning="Drain error — the washer cannot drain water out within the allowed time.",
   causes=["Clogged drain pump filter (the most common cause — coins, lint and small items collect there)",
           "Kinked, blocked or frozen drain hose",
           "Drain pump impeller jammed or pump motor failed",
           "Drain hose installed too high (over about 96 in / 244 cm total rise)"],
   checks=["Unplug the washer. Open the small panel at the bottom front and place a shallow tray and towel underneath.",
           "Unscrew the drain filter slowly, let the water run out through the small emergency hose first if fitted, then remove and clean the filter.",
           "Check the drain hose along its full length for kinks and blockages, and make sure it is not pushed too far down the standpipe.",
           "Plug back in and run a rinse-and-spin cycle. If OE returns with a clean filter and clear hose, the pump itself is the likely fault."],
   cost="Filter/hose fix: $0 DIY. Drain pump replacement: roughly $120–$250 with a technician, or $30–$60 for the part alone.",
   pro="Call a pro if the pump makes no sound at all during drain, if water leaks from underneath, or if the code returns after cleaning the filter."),
 dict(brand="LG", appliance="Washer", code="UE", slug="lg-washer-ue-error",
   meaning="Unbalanced load — the washer cannot distribute the laundry evenly enough to spin safely.",
   causes=["Laundry clumped on one side (single heavy item such as a blanket or bath mat)",
           "Load too small or too large",
           "Washer not level on the floor",
           "Worn suspension rods or shock absorbers (on older machines, when UE happens on almost every load)"],
   checks=["Pause the cycle, open the door and redistribute the laundry evenly around the drum. Add one or two similar items if washing a single heavy piece.",
           "Remove some items if the drum is packed full.",
           "Check the machine does not rock when you push its top corners; adjust the leveling feet until it is solid.",
           "Run the spin again. Occasional UE is normal; UE on every load points to worn suspension parts."],
   cost="$0 if it is just the load. Suspension rods/shocks: roughly $100–$220 fitted.",
   pro="Call a pro if UE appears on nearly every load even with balanced, medium loads and a level machine."),
 dict(brand="LG", appliance="Washer", code="IE", slug="lg-washer-ie-error",
   meaning="Inlet error — not enough water is entering the washer within the allowed time.",
   causes=["Water taps not fully open",
           "Clogged mesh filters in the inlet hoses",
           "Kinked inlet hoses or low household water pressure",
           "Faulty water inlet valve or frozen pipes in winter"],
   checks=["Make sure both hot and cold taps are fully open.",
           "Turn off the taps, unscrew the inlet hoses from the back of the washer and clean the small mesh filters inside the valve inlets.",
           "Straighten any kinks in the hoses and check water pressure at a nearby tap.",
           "Reconnect, and run a wash cycle. If IE returns with good pressure and clean filters, the inlet valve is the likely fault."],
   cost="$0 for taps/filters. Inlet valve replacement: roughly $130–$250 fitted.",
   pro="Call a pro if the valve buzzes but no water enters, or if there is any sign of leaking at the valve."),
 dict(brand="LG", appliance="Washer", code="dE", slug="lg-washer-de-error",
   meaning="Door error — the washer thinks the door is not closed or the door lock has not engaged. Variants dE1 and dE2 point to the door lock switch/sensor.",
   causes=["Door not fully closed or laundry caught in the seal",
           "Damaged or misaligned door latch/strike",
           "Failed door lock assembly (common on front loaders)",
           "Wiring fault between the lock and the control board (dE2)"],
   checks=["Open the door, check nothing is trapped in the rubber seal, and close it firmly until it clicks.",
           "Inspect the door strike (the plastic/metal catch on the door) for cracks or looseness.",
           "Unplug the machine for 5 minutes to reset the control, then try again.",
           "If the door visibly closes and latches but dE stays, the lock assembly has usually failed."],
   cost="$0 if it was laundry in the seal. Door lock replacement: roughly $120–$230 fitted; the part is typically $25–$60.",
   pro="Call a pro if the door will not unlock with laundry inside, or if you see scorch marks around the lock connector."),
 dict(brand="LG", appliance="Washer", code="LE", slug="lg-washer-le-error",
   meaning="Motor error — the motor is locked or overloaded and the drum cannot turn properly.",
   causes=["Overloaded drum or a very heavy single item",
           "Foreign object jammed between the drum and tub",
           "Failed rotor position (hall) sensor on direct-drive models",
           "Loose wiring to the motor or a faulty stator"],
   checks=["Unplug the washer for 10 minutes to let the motor cool and the control reset.",
           "Remove some laundry if the drum was overloaded, then try a smaller load.",
           "With the machine empty and unplugged, turn the drum by hand — it should rotate smoothly. Grinding or a hard stop suggests a jammed object.",
           "If LE returns on a light, empty load, the cause is electrical (sensor/stator), not the laundry."],
   cost="$0 for an overload reset. Hall sensor: roughly $120–$200 fitted. Stator/motor work: $250+.",
   pro="Call a pro if LE appears with an empty drum — sensor and motor diagnosis needs a multimeter."),
 dict(brand="LG", appliance="Washer", code="FE", slug="lg-washer-fe-error",
   meaning="Overflow error — the washer has filled with too much water.",
   causes=["Water inlet valve stuck open (water keeps entering even when it should stop)",
           "Faulty water-level (pressure) sensor or a blocked/disconnected pressure hose",
           "Excessive suds confusing the level sensing"],
   checks=["Turn off the water taps immediately if the drum is overfilling.",
           "Unplug the machine. If water continues to flow in with the power off, the inlet valve is mechanically stuck and must be replaced — keep the taps off.",
           "Run a drain-only cycle to empty the drum.",
           "If the level looked normal, check for oversudsing (too much or non-HE detergent) and run a rinse."],
   cost="Inlet valve: roughly $130–$250 fitted. Pressure sensor: roughly $110–$200 fitted.",
   pro="Call a pro promptly — an overflow fault can flood. If water enters with the machine unplugged, keep taps closed until the valve is replaced."),
 dict(brand="LG", appliance="Washer", code="PE", slug="lg-washer-pe-error",
   meaning="Pressure sensor error — the water-level sensor is not reporting correctly to the control board.",
   causes=["Failed water-level (pressure) sensor",
           "Pressure hose disconnected, kinked or blocked with residue",
           "Loose or corroded sensor wiring connector"],
   checks=["Unplug the machine for 5 minutes and restart — a one-off PE can be a glitch.",
           "If PE returns before or during filling, stop the cycle.",
           "The sensor and its thin air hose sit at the top of the tub; checking them means removing the top panel — only do this if you are comfortable, with the machine unplugged.",
           "Blow gently through the pressure hose (disconnected from the sensor) to confirm it is clear."],
   cost="Pressure sensor replacement: roughly $110–$200 fitted; the part is usually $15–$40.",
   pro="Call a pro if you are not comfortable removing panels — sensor testing needs a multimeter and the part must match your model."),
 dict(brand="LG", appliance="Washer", code="tE", slug="lg-washer-te-error",
   meaning="Heating sensor error — the thermistor that measures water temperature is faulty or out of range.",
   causes=["Failed thermistor (temperature sensor)",
           "Loose or damaged thermistor wiring",
           "Heating element fault confusing the temperature reading (less common)"],
   checks=["Unplug the washer for 10 minutes and restart the cycle — note whether tE appears right away or during heating.",
           "Try a cold-water wash: if the machine completes cold cycles but fails on hot ones, the heating circuit is involved.",
           "Beyond this, diagnosis means testing the thermistor resistance at the heater assembly — technician territory for most owners."],
   cost="Thermistor replacement: roughly $110–$190 fitted. Heating element: roughly $150–$280 fitted.",
   pro="Call a pro for tE in most cases — it is an electrical diagnosis, and there is no safe DIY part swap without testing first."),
 dict(brand="LG", appliance="Washer", code="CL", slug="lg-washer-cl-error",
   meaning="Not an error — CL means Child Lock (Control Lock) is switched on, so the buttons are disabled.",
   causes=["Child Lock was activated intentionally or by accident"],
   checks=["On most LG models, press and hold the Child Lock button (often labelled, or the two buttons marked with a small lock icon) for 3 seconds to switch it off.",
           "On many models it is the 'Temp.' + 'Rinse' buttons, or a dedicated lock button — check the panel markings around the buttons for a lock symbol.",
           "The display returns to normal once CL clears. No repair is needed."],
   cost="$0 — CL is a feature, not a fault.",
   pro="No pro needed. If buttons stay unresponsive after turning CL off, unplug for 5 minutes; if still dead, the control panel may be faulty."),
 # ---------------- SAMSUNG WASHER ----------------
 dict(brand="Samsung", appliance="Washer", code="4C", slug="samsung-washer-4c-error",
   meaning="Water supply error (4C, older models 4E) — the washer is not filling with water properly.",
   causes=["Water taps closed or not fully open",
           "Clogged mesh filters in the water inlets",
           "Kinked inlet hose or low water pressure",
           "Frozen hoses in winter, or a failed inlet valve"],
   checks=["Confirm both supply taps are fully open and water pressure is normal elsewhere in the home.",
           "Close the taps, disconnect the inlet hoses at the washer and clean the mesh filters.",
           "Check the hoses for kinks and make sure the drain hose is not inserted too far into the standpipe (which can siphon water out as fast as it fills).",
           "Restart the cycle. Persistent 4C with good pressure means the inlet valve or its wiring needs testing."],
   cost="$0 for taps/filters. Inlet valve: roughly $130–$250 fitted.",
   pro="Call a pro if 4C returns with verified pressure and clean filters."),
 dict(brand="Samsung", appliance="Washer", code="5C", slug="samsung-washer-5c-error",
   meaning="Drain error (5C, shown as 5E/SE or nd on some models) — water is not draining from the drum.",
   causes=["Clogged debris (pump) filter on front loaders",
           "Blocked or kinked drain hose",
           "Drain pump jammed by a coin or button, or pump failed"],
   checks=["Unplug the machine. On front loaders, open the bottom-front flap, drain via the emergency hose into a tray, then unscrew and clean the debris filter.",
           "Check the drain hose for kinks and blockages and confirm the standpipe is not blocked.",
           "Run a spin-only cycle and listen: a humming pump with no draining means a jam or a failed pump."],
   cost="$0 for a filter clean. Drain pump: roughly $120–$250 fitted.",
   pro="Call a pro if the filter and hose are clear but the machine still will not drain.",
   img=dict(src="/images/samsung-washer-5c-display.svg", w=640, h=400,
            alt="Samsung washing machine 5C error code on display — illustration of a washer control panel showing 5C",
            caption="Illustration: a Samsung washing machine control panel displaying the 5C drain error code. The dashed outline marks the debris filter flap — the first place to check for a 5C.")),
 dict(brand="Samsung", appliance="Washer", code="UE", slug="samsung-washer-ue-error",
   meaning="Unbalanced load error (UE/UB) — the washer cannot balance the load for spinning.",
   causes=["Single heavy item or laundry bunched to one side",
           "Too few items (one towel can trigger it)",
           "Machine not level, or worn dampers on older machines"],
   checks=["Redistribute the load evenly; add an item or two if washing one heavy piece.",
           "Make sure the machine sits level and does not rock.",
           "If UE happens on most loads, the suspension is likely worn."],
   cost="$0 for load/level fixes. Dampers: roughly $100–$220 fitted.",
   pro="Call a pro if UE is constant on normal, balanced loads."),
 dict(brand="Samsung", appliance="Washer", code="dC", slug="samsung-washer-dc-error",
   meaning="Door error (dC, shown as dE on some models) — the door is open or the door lock is not engaging.",
   causes=["Door not fully shut or laundry in the seal",
           "Damaged door latch or lock switch",
           "On AddWash models, the extra door not closed properly"],
   checks=["Open and firmly re-close the door; check the seal for trapped clothing.",
           "Inspect the latch for damage and clean around the lock.",
           "Power off for 5 minutes and retry. A door that latches but still shows dC usually needs a new lock."],
   cost="$0 if obstruction. Door lock: roughly $120–$230 fitted.",
   pro="Call a pro if the door is stuck locked with laundry inside."),
 dict(brand="Samsung", appliance="Washer", code="LC", slug="samsung-washer-lc-error",
   meaning="Leak error (LC, shown as LE on some models) — the leak sensor has detected water in the base of the machine.",
   causes=["Leaking hose connection or internal hose",
           "Too much detergent causing overflow of suds",
           "Damaged door seal or drain pump housing"],
   checks=["Unplug the machine and turn off the water supply.",
           "Check behind and under the machine for water and inspect hose connections.",
           "Let the base dry fully (this can take many hours) — the code may clear once the sensor is dry, but only run the machine while watching it, to find whether it leaks again.",
           "If it leaks again, stop using it until the source is found."],
   cost="Hose/seal fixes: roughly $100–$250 fitted depending on the part.",
   pro="Call a pro if you cannot see where the water comes from — internal leaks need panel removal."),
 dict(brand="Samsung", appliance="Washer", code="SUD", slug="samsung-washer-sud-error",
   meaning="Excess suds (SUD/5d) — the washer has detected too much foam and pauses to let it break down.",
   causes=["Too much detergent, or non-HE detergent in a high-efficiency machine",
           "Detergent build-up in the drum over time"],
   checks=["Wait — the machine usually clears SUD by itself once the suds settle.",
           "Run an empty rinse or a tub-clean cycle.",
           "Use HE detergent and reduce the dose — most loads need far less than the cap suggests."],
   cost="$0.",
   pro="No pro needed unless SUD appears even with tiny amounts of HE detergent, which can point to a sensor issue."),
 dict(brand="Samsung", appliance="Washer", code="1E", slug="samsung-washer-1e-error",
   meaning="Water level sensor error (1E, older models E7; also shown as 1C) — the water level sensor is not reporting correctly, so the washer stops and usually drains for about 3 minutes.",
   causes=["Failed water level (pressure) sensor",
           "Pressure hose to the sensor kinked, folded or clogged with residue",
           "Loose or corroded sensor wiring connector",
           "Excess suds confusing the level reading"],
   checks=["Switch the washer off at the mains, wait 1 minute, then switch it back on and start a new programme — a one-off 1E can be a glitch.",
           "Check for leaks around and under the machine; even a small leak can trigger the sensor.",
           "Check the hoses behind the washer are not kinked, and run an empty cycle with no detergent — if suds appear, keep running empty cycles until they stop, then retry.",
           "If 1E returns right away on an empty drum, the sensor or its hose is the likely fault — that is technician work."],
   cost="Water level sensor replacement: roughly $110–$200 fitted; the part is usually $15–$40.",
   pro="Call a pro if 1E returns after a power reset with no leaks and no suds — sensor testing needs a multimeter and the part must match your model.",
   verified="29 Nov 2026"),
 # ---------------- WHIRLPOOL WASHER ----------------
 dict(brand="Whirlpool", appliance="Washer", code="F21", slug="whirlpool-washer-f21-error",
   meaning="Long drain error (F21, shown as F02 or F/02 on older Duet models) — the washer is taking too long to drain the water out.",
   causes=["Clogged drain pump filter (the most common cause)",
           "Kinked, frozen or blocked drain hose, or a hose raised more than 96 in (2.4 m) above the floor",
           "Drain pump jammed by a coin or small item, or pump failed",
           "Excessive suds slowing the drain"],
   checks=["Press PAUSE/CANCEL twice to cancel the cycle, then unplug the washer.",
           "On front loaders the pump filter is behind the lower front panel (or a small access door): place towels down, unscrew it slowly and clean it out.",
           "Check the drain hose along its length for kinks or blockages and confirm it is not raised more than 96 in above the floor.",
           "Plug back in, re-select the cycle and press START. If F21 returns with a clean filter and clear hose, the pump is the likely fault."],
   cost="$0 for a filter/hose clean. Drain pump replacement: roughly $120–$250 fitted.",
   pro="Call a pro if the filter and hose are clear but the washer still will not drain.",
   verified="29 Nov 2026"),
 dict(brand="Whirlpool", appliance="Washer", code="F20", slug="whirlpool-washer-f20-error",
   meaning="Water inlet problem (F20, shown as F/H on older Duet models; F8E1 on newer models) — no water, or not enough water, is entering the washer.",
   causes=["Hot and cold water taps not fully open",
           "Clogged mesh screens where the inlet hoses meet the washer",
           "Kinked or frozen inlet hoses, or low household water pressure",
           "Failed water inlet valve"],
   checks=["Press PAUSE/CANCEL twice to cancel the cycle, then unplug the washer.",
           "Check both hot and cold taps are fully open and water pressure is normal at a nearby tap.",
           "Turn off the taps, disconnect the inlet hoses at the washer and clean the small mesh screens inside.",
           "Reconnect, plug in, re-select the cycle and press START. If F20 returns with good pressure and clean screens, the inlet valve is the likely fault."],
   cost="$0 for taps/screens. Inlet valve replacement: roughly $130–$250 fitted.",
   pro="Call a pro if the valve buzzes but no water enters, or if there is any sign of leaking at the valve.",
   verified="29 Nov 2026"),
 dict(brand="Whirlpool", appliance="Washer", code="F/dL", slug="whirlpool-washer-fdl-error",
   meaning="Door lock error (F/dL on older Duet models — the display alternates between 'F' and 'dL'; shown as F22 on later models) — the door cannot be locked, so the washer will not start.",
   causes=["Door not fully closed, or laundry caught between the door and the seal",
           "Torn or damaged door seal (boot) stopping the door from closing properly",
           "Broken door lock mechanism or a loose wiring connection to the lock",
           "Items caught in the drain pump filter (can block the lock sequence on some models)"],
   checks=["Open the door and check nothing is caught between the door and the rubber seal; inspect the seal for rips or tears.",
           "Close the door firmly until it clicks — the washer tries to lock about six times before showing F/dL.",
           "Press PAUSE/CANCEL twice, then POWER and START to retry.",
           "If the door latches but F/dL stays, the lock assembly or its wiring has usually failed."],
   cost="$0 if it was laundry in the seal. Door lock replacement: roughly $120–$230 fitted; the part is typically $25–$60.",
   pro="Call a pro if the door will not unlock with laundry inside, or if the lock mechanism is visibly broken.",
   verified="29 Nov 2026"),
 dict(brand="Whirlpool", appliance="Washer", code="F22", slug="whirlpool-washer-f22-error",
   meaning="Front door lock error (F22 — the newer display form of F/dL) — the washer cannot lock the door, so the cycle will not start.",
   causes=["Door not firmly shut, or laundry sticking out past the door opening",
           "Overloaded drum keeping the door from closing completely",
           "Damaged door latch or failed door lock switch",
           "Loose wiring between the lock and the control board"],
   checks=["Press PAUSE/CANCEL twice to cancel the cycle.",
           "Open the door, check for laundry sticking out beyond the opening, and reduce the load if the drum is packed.",
           "Close the door firmly until it latches, then press POWER and select START.",
           "If the door visibly closes and latches but F22 stays, the lock assembly has usually failed."],
   cost="$0 if it was the load or the seal. Door lock replacement: roughly $120–$230 fitted.",
   pro="Call a pro if the door is stuck locked with laundry inside, or if the lock has failed after the checks above.",
   verified="29 Nov 2026"),
 # ---------------- LG DRYER ----------------
 dict(brand="LG", appliance="Dryer", code="D80", slug="lg-dryer-d80-error",
   meaning="Flow Sense warning — the dryer detects about 80% restriction in its exhaust airflow, so hot, moist air cannot leave the drum properly. Drying takes longer and the dryer runs hotter than normal.",
   causes=["Clogged lint filter (the most common cause — clean it before every load)",
           "Lint build-up in the exhaust duct behind the dryer or in the wall duct",
           "Crushed, kinked or disconnected exhaust duct behind the dryer",
           "Blocked or damaged exterior vent hood (flap stuck shut, or lint packed at the outlet)",
           "Exhaust duct too long or with too many bends for the dryer"],
   checks=["Unplug the dryer. Remove the lint filter, roll the lint off with your fingers, and wash the filter with soap and water if it is coated with residue; let it dry completely before reinstalling.",
           "With the dryer unplugged, inspect the exhaust duct behind it for crushing, kinks or disconnection, and clear any lint you can reach.",
           "Check the outside vent hood: clear lint and debris and make sure the flap opens freely.",
           "Reconnect the duct, plug the dryer back in and run a cycle. Check for strong airflow at the outside vent. If D80 returns with a clear vent, run the duct check in your owner's manual or contact LG support."],
   cost="$0 for a lint filter and duct clean. Professional vent cleaning: roughly $100–$200.",
   pro="Call a pro if the vent runs through walls or the roof and cannot be reached, or if you smell burning — stop using the dryer and have the dryer and vent inspected before using it again.",
   verified="3 Dec 2026"),
 dict(brand="LG", appliance="Dryer", code="D90", slug="lg-dryer-d90-error",
   meaning="Flow Sense warning — the dryer detects about 90% restriction in its exhaust airflow. The dryer will shut itself down to protect against overheating; do not keep running it until the vent is cleared.",
   causes=["Severely clogged exhaust duct (lint packed in the wall duct or at the outside vent)",
           "Clogged or residue-coated lint filter",
           "Crushed or kinked duct behind the dryer",
           "Exterior vent flap stuck shut or blocked",
           "Excessive duct length or too many bends"],
   checks=["Stop using the dryer. Unplug it and clean the lint filter thoroughly — wash it with soap and water if it is coated with residue and let it dry completely.",
           "With the dryer unplugged, inspect the exhaust duct behind it for crushing, kinks or disconnection, and clear any lint you can reach.",
           "Check the outside vent hood: clear lint and debris and make sure the flap opens freely.",
           "If the household duct is long or inaccessible, have a vent cleaning specialist inspect and clean it. Reconnect, plug back in and run a cycle — if D90 returns with a confirmed-clear vent, contact LG support."],
   cost="$0 for a filter and accessible duct clean. Professional vent cleaning: roughly $100–$200.",
   pro="Stop using the dryer until the vent is inspected and cleared. Call a vent-cleaning professional if the duct is long or inaccessible, or LG service if the code persists with a confirmed-clear vent.",
   verified="3 Dec 2026"),
 dict(brand="LG", appliance="Dryer", code="D95", slug="lg-dryer-d95-error",
   meaning="Flow Sense warning — the dryer detects about 95% restriction in its exhaust airflow, the most severe Flow Sense level. Hot, moist air can barely leave the drum, so stop using the dryer until the vent is cleared.",
   causes=["Severely clogged exhaust duct (lint packed in the wall duct or at the outside vent — the most common cause)",
           "Clogged or residue-coated lint filter",
           "Crushed, kinked or disconnected duct behind the dryer",
           "Exterior vent flap stuck shut or blocked",
           "Excessive duct length or too many bends"],
   checks=["Stop using the dryer. Unplug it and clean the lint filter thoroughly — wash it with soap and water if it is coated with residue and let it dry completely before reinstalling.",
           "With the dryer unplugged, inspect every reachable section of the exhaust duct for crushing, kinks, damage or disconnection, and clear any lint you can reach.",
           "Check the outside vent hood: clear lint and debris and make sure the flap opens freely and exhaust air blows strongly outside.",
           "If the household duct is long or inaccessible, have a vent cleaning specialist inspect and clean it before running the dryer again."],
   cost="$0 for a filter and accessible duct clean. Professional vent cleaning: roughly $100–$200.",
   pro="Do not keep running the dryer at D95 — a near-blocked vent is an overheating and fire risk. Call a vent-cleaning professional if the duct runs through walls or the roof, or LG service if D95 returns with a confirmed-clear vent.",
   desc="LG dryer error D95: exhaust airflow about 95% blocked. Learn the safe vent checks to clear it and when to call a vent specialist.",
   verified="15 Dec 2026"),
 dict(brand="LG", appliance="Dryer", code="tE1", slug="lg-dryer-te1-error",
   meaning="Thermistor error (tE1, also shown as tE3 on some models) — the dryer has detected a problem with its temperature sensor (thermistor), so it cannot trust its own temperature readings.",
   causes=["One-off control glitch after a power interruption (LG says a reset usually fixes it)",
           "Failed thermistor (temperature sensor)",
           "Loose or damaged wiring between the thermistor and the control board",
           "Faulty main control board misreading the sensor"],
   checks=["Reset the dryer the way LG advises: unplug it or trip its circuit breaker, press and hold Start/Pause for 5 seconds while it has no power, then restore power.",
           "Run a short timed dry cycle and watch whether tE1 returns.",
           "Clean the lint filter and check the exhaust vent outside for blockages — trapped heat can push temperatures out of range and stress the sensor.",
           "If tE1 returns after the reset with a clean vent, the thermistor or its wiring needs testing — technician work."],
   cost="$0 if the reset clears it. Thermistor replacement: roughly $120–$220 fitted.",
   pro="Call a pro if tE1 persists after the factory reset — LG advises repair service at that point, and sensor testing involves opening the dryer around 240 V circuits.",
   desc="LG dryer error tE1: thermistor (temperature sensor) problem. Try LG's reset first, then see when the sensor needs a technician.",
   verified="15 Dec 2026"),
 dict(brand="LG", appliance="Dryer", code="dE", slug="lg-dryer-de-error",
   meaning="Door error — the dryer thinks its door is not completely closed, so it will not start or it stops.",
   causes=["Door not fully closed, or clothing caught in the door (the most common cause)",
           "Lint filter not pushed all the way in, stopping the door closing properly",
           "Misaligned or bent door (check especially on a brand-new dryer)",
           "Failed door switch or latch sensor"],
   checks=["Open the door, make sure the lint filter is pushed all the way in and no clothing is stuck in the door, then close the door firmly.",
           "Look for visible door damage or misalignment — if a new dryer arrived with a bent door, contact the dealer.",
           "If there is no damage, reset the dryer: unplug it or trip the breaker, wait 5 seconds, plug it back in, close the door firmly, select a cycle and press Start.",
           "If dE appears again after the reset, the door switch needs service."],
   cost="$0 if it was clothing, the filter or a reset. Door switch replacement: roughly $90–$160 fitted.",
   pro="Call a pro if dE returns after the reset with the door visibly closed and latched — LG advises repair service at that point.",
   desc="LG dryer error dE: door not completely closed. Check the filter and door seal, reset the dryer, and see when the door switch needs service.",
   verified="15 Dec 2026"),
 dict(brand="LG", appliance="Dryer", code="tE2", slug="lg-dryer-te2-error",
   meaning="Thermistor error in cold conditions (tE2) — the dryer has detected a problem with its temperature sensor (thermistor), normally during cold conditions. LG says tE2 can appear during SteamFresh, Steam Sanitary or Steam Option cycles because the extra humidity makes the duct cool down too quickly.",
   causes=["Cold duct cooling too fast during a steam cycle (LG's usual explanation for tE2)",
           "Clogged lint filter or blocked exhaust vent disturbing airflow and temperature",
           "Failed thermistor (temperature sensor)",
           "Loose or damaged wiring between the thermistor and the control board"],
   checks=["If tE2 appeared during a steam cycle, follow LG's reset: power the dryer on, select the SteamFresh cycle, press More Time until 'big' shows in the display, then press Start.",
           "Clean the lint filter: remove lint between loads, wash the tray with warm water and a soft brush if it is coated, and let it dry before reinstalling.",
           "Check the exhaust vent outside: make sure the flappers open fully and are not jammed with lint, and clear any visible lint around the outlet.",
           "Run a short timed dry cycle. If tE2 returns after the reset with a clean filter and clear vent, the thermistor or its wiring needs testing."],
   cost="$0 if the steam reset, filter clean or vent clear fixes it. Thermistor replacement: roughly $120–$220 fitted.",
   pro="Call a pro if tE2 displays again after resetting the dryer — LG advises repair service at that point, and sensor testing involves opening the dryer around 240 V circuits.",
   desc="LG dryer error tE2: thermistor problem in cold or steam cycles. Clean the filter and vent, try LG's steam reset, and see when to call service.",
   diff="Moderate DIY", verified="29 Dec 2026"),
 # ---------------- SAMSUNG DRYER ----------------
 dict(brand="Samsung", appliance="Dryer", code="HE", slug="samsung-dryer-he-error",
   meaning="Heating error (HE, shown as HC on some models) — the dryer is getting too hot, or the heater is not working correctly. On heat-pump models it can mean the compressor is overheating.",
   causes=["Clogged lint screen or blocked exhaust vent trapping heat (the most common cause)",
           "Low supply voltage on electric models (heater not getting hot enough)",
           "Faulty thermistor or temperature sensor",
           "Failed heating element (electric) or burner not lighting (gas)",
           "Tripped circuit breaker on one leg of the 240 V supply"],
   checks=["Unplug the dryer (and on a gas dryer, close the gas valve). Clean the lint screen thoroughly and check the exhaust vent all the way outside for lint blockages.",
           "Check your home's circuit breakers — reset any that have tripped. On electric dryers both legs of the 240 V circuit must be live; if the drum turns but there is no heat, one leg may be down.",
           "Plug back in and run a short timed dry. If HE returns with a clean vent and good power, the heater, thermistor or control board needs testing — technician work."],
   cost="$0 for a lint/vent clean. Heating element: roughly $150–$300 fitted. Thermistor/sensor: roughly $120–$220 fitted.",
   pro="Call a pro if HE returns after cleaning the lint screen and vent — heater and sensor testing involves live 240 V circuits.",
   verified="3 Dec 2026"),
 dict(brand="Samsung", appliance="Dryer", code="9C1", slug="samsung-dryer-9c1-error",
   meaning="Voltage error (9C1, also shown as 9E, 2E or 9E1) — the voltage supplied to the dryer is abnormal, so the dryer stops to protect its electronics.",
   causes=["Dryer running on an extension cord or a shared circuit",
           "Power cord installed incorrectly (electric models)",
           "Low or unstable household voltage",
           "Dryer operated within 5 seconds of turning on a stacked washer (multi-control kit false alarm — fixed by a software update)",
           "Faulty main control board power sensing (if the supply is confirmed good)"],
   checks=["Plug the dryer directly into its own dedicated outlet — no extension cord, no shared circuit.",
           "Check the breaker for the dryer circuit and reset it if tripped. On electric models, confirm the power cord is installed correctly (check your installation manual).",
           "If the dryer is stacked on a washer with a multi-control kit, wait a few seconds after starting the washer before using the dryer, and check the SmartThings app for a software update.",
           "If the power supply is confirmed good and 9C1 returns, the board's power sensing circuit may be faulty."],
   cost="$0 if it was the cord or circuit. Electrician voltage check: roughly $100–$200. Control board: roughly $250–$450 fitted.",
   pro="Call an electrician if the outlet voltage is suspect, or a technician if the supply is good and the code keeps returning.",
   verified="3 Dec 2026"),
 dict(brand="Samsung", appliance="Dryer", code="tS", slug="samsung-dryer-ts-error",
   meaning="Temperature error (tS, in the same family as t5, tC and tE) — the dryer has an issue with its temperature or with the sensors that measure it. In Samsung's own manuals tS is listed as a clogged lint screen or restricted vent.",
   causes=["Clogged lint screen trapping heat in the dryer (Samsung's most common cause)",
           "Blocked or restricted exhaust vent system",
           "Faulty temperature sensor (thermistor)",
           "Heater fault driving drum temperature out of range"],
   checks=["Unplug the dryer (and on a gas dryer, close the gas valve). Clean the lint screen thoroughly.",
           "Check the exhaust vent all the way outside for lint blockages, crushed ducting and a stuck exterior flap; clear what you can reach.",
           "Plug back in and run a short timed dry cycle. If tS returns with a clean screen and clear vent, the sensor or heater needs testing.",
           "Do not keep running the dryer if it smells hot or scorched — stop and have it inspected."],
   cost="$0 for a lint screen and vent clean. Temperature sensor: roughly $120–$220 fitted. Professional vent cleaning: roughly $100–$200.",
   pro="Call a pro if tS continues after cleaning the lint screen and exhaust vent — Samsung advises requesting service at that point.",
   desc="Samsung dryer error tS: temperature or sensor issue, usually a clogged lint screen or vent. Clean both first, then see when to call service.",
   verified="15 Dec 2026"),
 dict(brand="Samsung", appliance="Dryer", code="dE", slug="samsung-dryer-de-error",
   meaning="Door open error (dE, also shown as dC on many models) — the dryer is being operated with the door open, or it thinks the door is open, so it will not start or it stops.",
   causes=["Door not fully closed or latched (the most common cause)",
           "Laundry caught in the door or door seal",
           "Child Lock switched on — Samsung notes dE can appear when you open the door even while the dryer is not operating",
           "Failed door switch or loose wiring in the door-sense circuit"],
   checks=["Close the door firmly until it latches, then start the cycle again.",
           "Open the door and check that no laundry is caught in the door or seal, then close it again.",
           "Check whether Child Lock is on and switch it off if it is — the code can show when the door is opened with Child Lock active.",
           "If dE remains with the door visibly closed and latched, unplug the dryer for at least 30 seconds, reconnect it, and try once more."],
   cost="$0 if it was the door, caught laundry or Child Lock. Door switch replacement: roughly $90–$160 fitted.",
   pro="Call a pro if dE remains after these checks — Samsung advises contacting a service center, as the door switch or its wiring then needs testing.",
   desc="Samsung dryer error dE: door is open or not latched. Close it fully, clear laundry from the seal, check Child Lock, and see when to call service.",
   diff="Easy DIY", verified="29 Dec 2026"),
 # ---------------- WHIRLPOOL DRYER ----------------
 dict(brand="Whirlpool", appliance="Dryer", code="F01", slug="whirlpool-dryer-f01-error",
   meaning="Main electronic control board failure (F01) — the dryer's main control board has failed, usually after a power surge or outage. The dryer cannot run until the board is reset or replaced.",
   causes=["Power surge, brownout or outage damaging the control board (the most common trigger)",
           "Burnt relay contact on the control board",
           "Damaged wiring or loose harness connections to the board",
           "Failed thermistor or door switch confusing the board (less common)"],
   checks=["Unplug the dryer (or switch off its breaker) for 10 minutes to let the board fully reset, then restore power and try a short timed dry cycle.",
           "If F01 returns immediately, the board has a permanent fault — note whether the dryer beeps continuously or stops mid-cycle.",
           "Do not open the control console yourself unless you are comfortable with mains-voltage electronics; board inspection means checking for scorch marks, burnt relays or loose harnesses with the power off."],
   cost="Control board replacement: roughly $250–$450 fitted; the part alone is typically $150–$300.",
   pro="Call a pro in most cases — F01 that survives a 10-minute power reset almost always needs a new main control board, and board replacement must match your exact model.",
   verified="3 Dec 2026"),
 dict(brand="Whirlpool", appliance="Dryer", code="PF", slug="whirlpool-dryer-pf-error",
   meaning="Power failure — the drying cycle was interrupted by a power failure. PF is a status message, not a failed part: the dryer is telling you the power went out mid-cycle.",
   causes=["Household power outage or brownout during the cycle (the usual cause)",
           "Tripped circuit breaker or a loose power cord interrupting supply",
           "Keys pressed during the 10-second power-up delay after power returned",
           "Electrical line noise during an outage confusing the control"],
   checks=["Touch and hold START to restart the interrupted cycle, or press POWER to clear the display, as Whirlpool advises.",
           "If there was a recent outage, turn off the dryer's household circuit breaker for one minute, reset it, wait through the 10-second power-up delay before touching any key, then monitor the dryer for a minute to confirm PF does not return.",
           "Check the breaker for the dryer circuit and confirm the power cord is firmly plugged into its dedicated outlet.",
           "If PF keeps appearing with no outage, check the outlet and cord for damage — with the dryer unplugged first."],
   cost="$0 in almost every case — PF normally just needs the cycle restarted. Electrician check for a suspect outlet: roughly $100–$200.",
   pro="Call an electrician if PF repeats without any household outage, or if the outlet or cord shows heat damage; call a technician only if PF survives a full breaker reset on confirmed-good power.",
   desc="Whirlpool dryer error PF: power failure interrupted the cycle. Hold Start to resume or Power to clear — and check this if PF keeps returning.",
   verified="15 Dec 2026"),
 dict(brand="Whirlpool", appliance="Dryer", code="AF", slug="whirlpool-dryer-af-error",
   meaning="Low airflow condition (AF) — the dryer is not moving enough air through the vent system. Whirlpool notes the dryer will continue to run with AF showing; press any key to clear the code and return to the estimated time remaining, but do not ignore it.",
   causes=["Clogged lint screen (the most common cause)",
           "Vent run from the dryer to the wall crushed or kinked",
           "Lint and debris packed in the vent run or the exterior vent hood",
           "Vent system longer than recommended, or with too many elbows for the vent type"],
   checks=["Clean the lint screen thoroughly — Whirlpool's first step for AF.",
           "Check the vent run from the dryer to the wall: straighten any crushing or kinks and confirm it is free of lint and debris.",
           "Confirm the exterior vent exhaust hood is free of lint and debris and its flap opens freely.",
           "Select a Timed Dry heated cycle and restart the dryer. If AF persists, have the entire home venting run cleaned."],
   cost="$0 for a lint screen and accessible vent clean. Professional vent cleaning: roughly $100–$200.",
   pro="Call a vent-cleaning professional if AF persists after the checks above, or if the vent run is long or inaccessible — restricted airflow is an overheating and fire risk.",
   desc="Whirlpool dryer error AF: low airflow. Clean the lint screen, check the vent run and outside hood, and see when the whole vent needs cleaning.",
   diff="Easy DIY", verified="29 Dec 2026"),
 # ---------------- BOSCH DISHWASHER ----------------
 dict(brand="Bosch", appliance="Dishwasher", code="E15", slug="bosch-dishwasher-e15-error",
   meaning="Water protection system activated (E15, also shown as F15) — water has been detected in the base pan under the tub, so the dishwasher stops to prevent flooding.",
   causes=["A leak from a hose, connection or the inlet valve letting water into the base pan",
           "A cracked tub, sump or pump housing leaking water downwards",
           "Oversudsing from the wrong detergent (hand dishwashing liquid) forcing water out of the tub",
           "A blocked filter causing water to overflow into the base"],
   checks=["Close the water tap and switch off the appliance, as Bosch advises for E15.",
           "Look for visible water under or behind the dishwasher and check the supply and drain hose connections for drips.",
           "Check the detergent: only dishwasher detergent belongs in the dispenser — never hand dishwashing liquid.",
           "If there is standing water in the base pan, do not keep running the machine; it must be dried out and the leak source found."],
   cost="Engineer visit and diagnosis: roughly $150–$300. Hose or inlet valve replacement: roughly $150–$350 fitted.",
   pro="Book a Bosch engineer — E15 means water is sitting in the base of the machine. The pan must be dried out and the leak traced, which usually means pulling the dishwasher out.",
   desc="Bosch dishwasher error E15: water in the base pan. Learn what triggers it, the safe first checks, and when to call a technician.",
   verified="6 Dec 2026"),
 dict(brand="Bosch", appliance="Dishwasher", code="E24", slug="bosch-dishwasher-e24-error",
   meaning="Drain error (E24, also shown as F24) — water is left in the appliance at the end of the programme because the waste water cannot drain away.",
   causes=["Blocked or kinked waste water (drain) hose (the most common cause)",
           "Blocked filters in the tub bottom",
           "The programme has not finished yet — the display has not reached 0:00",
           "Drain connection at the sink or garbage disposal blocked"],
   checks=["Wait until the programme ends (the display shows 0:00) or run the Reset function — E24 during a cycle is often just a cycle still running.",
           "Check the drain hose along its full length for kinks and blockages, and make sure it is not pushed too far into the standpipe.",
           "Remove and clean the filters in the tub bottom, then refit them until they click into place.",
           "If you have a garbage disposal, check the drain connection (knockout plug) is open and the disposal is clear. Run a short cycle to test."],
   cost="$0 if it was the hose or filters. Drain pump replacement: roughly $150–$300 fitted.",
   pro="Call a pro if E24 returns with a clear hose, clean filters and a finished programme — the drain pump itself may have failed.",
   desc="Bosch dishwasher error E24: the drain hose is blocked or kinked. Find the cause and the safe DIY fix.",
   verified="6 Dec 2026"),
 dict(brand="Bosch", appliance="Dishwasher", code="E25", slug="bosch-dishwasher-e25-error",
   meaning="Drain pump error (E25) — the waste water pump is blocked, or its cover is not locked in position, so water cannot be pumped out.",
   causes=["Food debris or a small object (glass shard, bone) jamming the drain pump impeller",
           "The pump cover not locked in position after cleaning",
           "Blocked filters letting debris reach the pump"],
   checks=["Switch off the appliance, pull out the mains plug and turn off the water tap.",
           "Remove the filters and scoop out the standing water, then lift out the drain pump cover (it twists off) and remove any debris from the impeller — wear gloves, glass shards are common here.",
           "Refit the pump cover until it clicks firmly into position, then refit the filters.",
           "Restore power and water and run a short cycle. If E25 clears, the pump was simply blocked."],
   cost="$0 if it was debris in the pump. Drain pump replacement: roughly $150–$300 fitted.",
   pro="Call a pro if the pump makes no sound at all, if E25 returns right after cleaning, or if the impeller will not turn freely.",
   desc="Bosch dishwasher error E25: the drain pump is blocked. Learn the cause, how to clean the pump, and when to call a pro.",
   verified="6 Dec 2026"),
 # ---------------- LG DISHWASHER ----------------
 dict(brand="LG", appliance="Dishwasher", code="AE", slug="lg-dishwasher-ae-error",
   meaning="Leak error (AE, also shown as E1 on some models) — water has been detected inside the dishwasher, activating the float switch. The dishwasher keeps draining to protect your floor.",
   causes=["Oversudsing from the wrong detergent — hand dishwashing liquid or too much detergent is the most common trigger",
           "The dishwasher is not level, or the door is misaligned, letting water reach the float switch",
           "A damaged or dirty door gasket letting water leak out of the tub",
           "A leak from a hose or connection under the machine"],
   checks=["Check the detergent: use dishwasher detergent only, filled to the marked 15 or 25 line — never dishwashing liquid, and never overfill the dispenser.",
           "Inspect the door gasket for buildup or damage and clean it with a damp cloth; make sure no rack or tall item is pressing on the door seal.",
           "Check the unit is level front-to-back and side-to-side with a spirit level; adjust the leveling feet if it is not.",
           "If there is no visible leak, unplug the dishwasher and dry out the drain pan underneath — if AE returns after that, the float switch or a hidden leak needs a technician."],
   cost="$0 for a detergent or leveling fix. Door gasket replacement: roughly $100–$200 fitted. Leak repair: roughly $150–$350.",
   pro="Call a pro if AE persists with the correct detergent, a level unit and a dry drain pan — the leak is internal and the machine usually needs to be pulled out to find it.",
   desc="LG dishwasher error AE: a leak inside the dishwasher. Find the likely causes, safe checks, and when to call a technician.",
   verified="6 Dec 2026"),
 # ---------------- SAMSUNG DISHWASHER ----------------
 dict(brand="Samsung", appliance="Dishwasher", code="LC", slug="samsung-dishwasher-lc-error",
   meaning="Leakage error (LC, also shown as LE) — the leak sensor has detected moisture where it should not be. The dishwasher turns itself on and keeps draining until the moisture is gone.",
   causes=["A leak from the water supply or drain hose, or a loose hose connection",
           "A worn drain pump gasket leaking during the cycle",
           "Oversudsing from the wrong detergent or too much rinse aid",
           "A clogged filter, or the dishwasher leaning forward (not level)"],
   checks=["Close the water supply valve and switch off the dishwasher at the circuit breaker, as Samsung advises for LC.",
           "Inspect the water supply and drain hoses along their full length for leaks, kinks or loose connections; tighten any loose connection.",
           "Check the dishwasher is level front-to-back and side-to-side, and clean the door gasket of debris.",
           "Clean the filter in the tub bottom and confirm only dishwasher detergent is used, in the right amount.",
           "Wipe the sensor area under the dishwasher dry and let it dry completely before restoring power — LC often clears once the sensor is dry."],
   cost="$0 for a hose tightening, filter clean or leveling fix. Hose or pump gasket replacement: roughly $150–$300 fitted.",
   pro="Call a pro if LC returns after the sensor area is fully dry and the hoses, filter and leveling all check out — the leak is internal (pump, tub or dispenser).",
   desc="Samsung dishwasher error LC: the leak sensor found moisture. Learn the likely causes and safe checks before calling for service.",
   verified="6 Dec 2026"),
 # ---------------- DISHWASHER BATCH 17 DEC 2026 ----------------
 dict(brand="Bosch", appliance="Dishwasher", code="E22", slug="bosch-dishwasher-e22-error",
   meaning="Filter blocked (E22) — the filter in the bottom of the tub is clogged with food debris, so water cannot pass through it properly. Bosch treats E22 as a cleaning reminder, not a breakdown.",
   causes=["Food debris and grease clogging the filter system in the tub bottom (the cause Bosch names for E22)",
           "The filter not locked back into position after a previous clean",
           "Debris at the drain pump cover under the filter, or a kinked drain hose / blocked air gap (Bosch's next checks if E22 returns)"],
   checks=["Switch off the dishwasher and let the tub cool before reaching inside — the water in the sump can be hot after a cycle.",
           "Pull out the lower rack, twist the filter system out of the tub floor and separate its parts.",
           "Wash every filter part under running water with mild soap and a soft brush, as Bosch advises, then refit them until they lock into place.",
           "Run a short rinse cycle. If E22 returns with a clean, locked filter, check the pump cover under the filter is clicked down and the drain hose has no kinks."],
   cost="$0 in almost every case — E22 is a filter clean. A technician visit if it keeps returning: roughly $100–$200.",
   pro="Call Bosch service if E22 returns right after a thorough filter clean with the filter locked in and the drain hose clear — the blockage is deeper in the pump or drain path.",
   desc="Bosch dishwasher error E22: the filter is blocked. Learn how to clean it the Bosch way and clear the code in minutes.",
   verified="17 Dec 2026"),
 dict(brand="LG", appliance="Dishwasher", code="OE", slug="lg-dishwasher-oe-error",
   meaning="Water outlet error (OE) — the tub has not drained fully, so the dishwasher stops with water still inside. LG names two causes: a filter covered with foreign objects, or a compressed or broken drain hose.",
   causes=["The filter in the tub bottom covered with food residue and foreign objects (LG's first cause)",
           "The drain hose compressed, kinked or broken behind or under the dishwasher",
           "The end of the drain hose sitting lower than 30 cm above the floor, letting water flow back"],
   checks=["Wait about 30 minutes after the dishwasher stops before touching the filter — LG warns the tub is hot enough to burn your hand.",
           "Remove the lower rack, turn the filter counterclockwise and lift it out; separate the inner filter from the stainless steel filter and wash both in running water.",
           "Refit the filter and turn it clockwise until it clicks, then run a short cycle to test the drain.",
           "Close the water valve and check the drain hose for compressed or kinked sections; straighten it and confirm its end sits at least 30 cm above the floor."],
   cost="$0 if it was the filter or the hose. Drain pump replacement: roughly $150–$300 fitted.",
   pro="Call a pro if OE returns with a clean filter and a straight, correctly raised drain hose — the drain pump itself may have failed. On a newly installed dishwasher, LG advises contacting the installer.",
   desc="LG dishwasher error OE: the tub will not drain. Clean the filter, check the hose, and clear the outlet error safely.",
   verified="17 Dec 2026"),
 dict(brand="LG", appliance="Dishwasher", code="IE", slug="lg-dishwasher-ie-error",
   meaning="Water inlet error (IE) — the specified amount of water is not being supplied to the tub, so the dishwasher stops and chimes. LG names three causes: a water outage, a bent supply hose, or a closed water inlet valve.",
   causes=["The water inlet valve under the sink closed or only partly open — common after installation or plumbing work (LG's first check)",
           "The water supply hose pressed, bent or kinked behind the dishwasher",
           "A water outage, or very low household water pressure"],
   checks=["Check the kitchen tap: if there is no water there either, it is an outage — wait for supply to return and restart the cycle.",
           "Open the sink cabinet and turn the dishwasher's inlet valve counterclockwise until fully open; check the shut-off valve above it is open too.",
           "Trace the supply hose and straighten any pressed or kinked section; move anything heavy resting on it.",
           "Restart the cycle. On a newly installed or recently moved dishwasher, LG advises contacting the installer if IE persists."],
   cost="$0 in almost every case — IE is usually a closed valve or kinked hose. Inlet valve replacement: roughly $150–$250 fitted.",
   pro="Call a pro if IE returns with the valves fully open, a straight hose and normal tap pressure — the inlet valve or water level sensing needs testing.",
   desc="LG dishwasher error IE: no water is reaching the tub. Check the valve and hose first — the usual fix costs nothing.",
   verified="17 Dec 2026"),
 dict(brand="Samsung", appliance="Dishwasher", code="5C", slug="samsung-dishwasher-5c-error",
   meaning="Drainage error (5C, also shown as 5E) — the dishwasher cannot drain the water out. Samsung names a blocked or frozen drain hose, a clogged filter, or a drain pump problem as the causes.",
   causes=["The filter in the tub bottom clogged with food waste (Samsung's first check)",
           "The drain hose bent, folded, clogged or frozen",
           "Debris such as broken plate fragments jamming the drain pump impeller",
           "A control board or pressure sensor fault (Samsung's last resort — service only)"],
   checks=["Cancel the cycle, close the water supply valve and switch the dishwasher off before reaching inside.",
           "Remove the filter from the tub bottom and clean it thoroughly, then check the drain hole in the sump for debris.",
           "Check the drain hose along its full length: straighten any bend or fold and clear any clog; thaw a frozen hose with warm water.",
           "Run a short cycle to test. If 5C returns, the pump impeller may be jammed with debris."],
   cost="$0 if it was the filter or hose. Drain pump replacement: roughly $150–$300 fitted.",
   pro="Contact Samsung service if 5C persists with a clean filter and a clear, straight drain hose — Samsung directs owners to a service center for pump, board or sensor faults.",
   desc="Samsung dishwasher error 5C: the dishwasher will not drain. Clean the filter, check the hose, and clear the code safely.",
   verified="17 Dec 2026"),
 dict(brand="Whirlpool", appliance="Dishwasher", code="F9E1", slug="whirlpool-dishwasher-f9e1-error",
   meaning="Long drain (F9E1) — the dishwasher is taking too long to pump the water out, so the control stops the cycle with water still in the tub. On models without a display it flashes as nine flashes, a pause, then one flash.",
   causes=["A dirty filter in the tub bottom slowing the drain (Whirlpool's first check)",
           "A kinked, pinched or clogged drain hose, or a hose installed at the wrong height",
           "The garbage disposer knockout plug still in place, or a blocked air gap, on the drain connection",
           "Excess suds from the wrong detergent slowing drainage"],
   checks=["Remove the filter from the tub bottom and clean it thoroughly under running water, as Whirlpool advises.",
           "Check the drain hose from the back of the dishwasher to the sink for kinks, pinches and clogs, and confirm it rises in a high loop before dropping to the drain.",
           "If the hose connects to a garbage disposer, run the disposer to clear it; on a new installation, confirm the knockout plug was removed. Clear the air gap cap if you have one.",
           "Disconnect power for 30 seconds (unplug or switch off the breaker), restore it, and run a short cycle to test the drain."],
   cost="$0 if it was the filter, hose or disposer plug. Drain pump replacement: roughly $150–$300 fitted.",
   pro="Call a pro if F9E1 returns with a clean filter, a clear drain path and a power reset — the drain pump may be jammed or failing.",
   desc="Whirlpool dishwasher error F9E1: long drain, water left in the tub. Clean the filter and clear the drain path step by step.",
   verified="17 Dec 2026"),
 # ---------------- DISHWASHER BATCH 31 DEC 2026 ----------------
 dict(brand="LG", appliance="Dishwasher", code="FE", slug="lg-dishwasher-fe-error",
   meaning="Excess water error (FE, grouped by LG as FE/AE(RE)) — more water than the standard amount has entered the dishwasher, or a leak has been detected. The dishwasher keeps draining to protect the appliance and your floor from potential leaks.",
   causes=["Oversudsing from dishwashing liquid or the wrong detergent (LG's first cause)",
           "The dishwasher is not level, or the door is not aligned, letting water reach the leak sensor",
           "A leak inside the machine, from a hose, connection or the door seal",
           "Water poured into the Heat Dry blower on Dynamic Heat Dry models, mistaking it for the water-softening-system cap"],
   checks=["Check the detergent first: use detergent formulated for dishwashers only — never dishwashing liquid — and do not overfill the dispenser.",
           "Load big plates and pots upside down, as LG advises, so they do not hold water that spills toward the sensor.",
           "Check the dishwasher is level front-to-back and side-to-side and that the door aligns and closes evenly; LG advises requesting service if the unit is not level.",
           "On Dynamic Heat Dry models, never pour water through the Heat Dry blower; if water was poured in on a built-in model, LG says do not pull the unit out — request service to avoid floor damage.",
           "If no water is leaking onto the floor but FE still shows, unplug the dishwasher (or switch off its power switch or power strip if the plug is behind the unit) and request service, as LG directs."],
   cost="$0 if it was detergent or loading. Leveling or door alignment by a technician: roughly $100–$200. Leak repair: roughly $150–$350.",
   pro="Call LG service if FE persists with the correct detergent on a level unit, or if no leak is visible on the floor — LG directs owners to unplug the dishwasher and request service in both cases.",
   desc="LG dishwasher error FE: excess water or a leak inside. Check detergent, loading and leveling first — then know when LG says call service.",
   diff="Moderate DIY", verified="31 Dec 2026"),
 dict(brand="Samsung", appliance="Dishwasher", code="4C", slug="samsung-dishwasher-4c-error",
   meaning="Water supply error (4C, also shown as 4E) — the dishwasher is not getting the water it needs to fill, so the cycle stops. Samsung names the supply valve, the supply hose and, last, the control board.",
   causes=["The water supply valve under the sink closed or only partly open (Samsung's first check)",
           "The supply hose bent or folded behind the dishwasher",
           "The filter on the water supply valve clogged with foreign substances",
           "A frozen or ice-covered supply valve or hose in cold weather",
           "A defective water supply valve, or a control board failure (Samsung's last resorts — service only)"],
   checks=["Open the water supply valve fully and confirm the kitchen tap has water — a closed valve or a supply outage is the usual story.",
           "Trace the supply hose and straighten any bent or folded section; move anything heavy resting on it.",
           "Clean any foreign material from the filter on the water supply valve, as Samsung advises.",
           "If the valve is frozen, repeatedly soak a towel in 50–60°C hot water and wrap it around the valve part — Samsung warns to avoid burns from excessively hot water. For a frozen hose, remove it and soak it in warm water to melt the ice, taking care not to break the hose.",
           "Restart the cycle to test the fill."],
   cost="$0 if it was a closed valve, kinked hose or clogged filter. Water inlet valve replacement: roughly $150–$250 fitted.",
   pro="Contact Samsung service if 4C returns with the valve fully open, a straight hose and a clean valve filter — Samsung directs owners to a service centre for a defective supply valve or control board failure.",
   desc="Samsung dishwasher error 4C (4E): water is not getting in. Open the valve, straighten the hose and clear the inlet filter step by step.",
   diff="Easy DIY", verified="31 Dec 2026"),
 dict(brand="Whirlpool", appliance="Dishwasher", code="F8E3", slug="whirlpool-dishwasher-f8e3-error",
   meaning="Cycle ends too early (F8E3, shown as F8 E3) — the dishwasher finishes the cycle prematurely, leaving dishes dirty and wet. In Whirlpool's manual this points to a clogged filter, a drain hose siphoning water away, excess foam, or air in the water supply. Codes vary by model, so check your own manual if your machine shows F8E3 with different symptoms.",
   causes=["The filter clogged with food residues or limescale (Whirlpool's first cause)",
           "The drain hose positioned too low, siphoning water into the home sewage system as the dishwasher tries to fill",
           "An excessive amount of foam, from detergent measured out incorrectly or not suitable for dishwashers",
           "Air in the water supply, from a leak or another issue letting air into the supply line"],
   checks=["Clean the filter in the tub bottom thoroughly and descale the appliance, following the filter-cleaning and descaling instructions in your manual.",
           "Check the end of the drain hose is placed at the correct height (see the installation section of your manual) so water cannot siphon out; if it is siphoning into the sewage system, a siphon breaker or air admittance valve may need to be installed.",
           "Check the detergent: measure it out correctly and use only detergent suitable for dishwashers — excess foam alone can end the cycle early.",
           "Check the water supply for leaks or other issues letting air inside, then run a short cycle to test."],
   cost="$0 if it was the filter, foam or hose height. A plumber fitting a siphon breaker: roughly $100–$250.",
   pro="Call Whirlpool after-sales service if F8E3 returns with a clean filter, correct detergent, a correctly raised drain hose and no air in the supply — state the codes on the product identification plate when you contact them.",
   desc="Whirlpool dishwasher error F8E3: the cycle ends too early. Clean the filter, check foam and drain hose height to fix it.",
   diff="Easy DIY", verified="31 Dec 2026"),
 # ---------------- SAMSUNG REFRIGERATOR ----------------
 dict(brand="Samsung", appliance="Refrigerator", code="22E", slug="samsung-refrigerator-22e-error",
   meaning="Fridge fan error (22E, also shown as 22C) — the fan that circulates cold air in the refrigerator compartment is not turning as it should.",
   causes=["Ice or frost built up around the fridge fan, often after the door was left open too long",
           "A door gasket that does not seal, letting moist air in to freeze around the fan",
           "The fridge fan motor itself has failed"],
   checks=["Move perishable food to a cooler or another refrigerator first.",
           "Unplug the refrigerator and leave the doors open for a few hours so any ice around the fan melts, as Samsung advises for 22E.",
           "Check the door gaskets make full contact all the way around and that nothing inside stops the doors closing completely.",
           "Plug the refrigerator back in, close the doors and resume normal operation. If 22E returns, request service."],
   cost="$0 if a manual defrost clears it. Fridge fan motor replacement: roughly $250–$450 fitted.",
   pro="Call a pro if 22E returns after a full defrost with sealing doors — the fan motor or its circuit has likely failed.",
   desc="Samsung refrigerator error 22E (22C): the fridge fan is not turning. Learn the safe defrost fix and when to call for service.",
   verified="8 Dec 2026"),
 dict(brand="Samsung", appliance="Refrigerator", code="21E", slug="samsung-refrigerator-21e-error",
   meaning="Freezer fan error (21E) — the electronics are not sensing rotation feedback from the freezer fan when it is supposed to be turning.",
   causes=["The freezer fan is frozen up with ice, usually from a door left open or a gap in the door gasket",
           "The freezer is packed so full the doors cannot close completely",
           "The freezer fan motor itself has failed"],
   checks=["Check the unit is not packed so full that it prevents the doors from closing completely.",
           "Check the door gaskets make a full contact connection all the way around the door.",
           "If you wish, defrost the unit: move the food out, unplug the refrigerator and leave the doors open until the ice melts.",
           "Plug it back in and watch whether 21E returns. Samsung advises requesting service if it does."],
   cost="$0 if defrosting and fixing the door seal clears it. Freezer fan motor replacement: roughly $250–$450 fitted.",
   pro="Call a pro if 21E returns after defrosting with doors that seal — the fan motor or its feedback circuit needs testing.",
   desc="Samsung refrigerator error 21E: the freezer fan is not turning. Learn the likely causes, safe checks and repair costs.",
   verified="8 Dec 2026"),
 dict(brand="Samsung", appliance="Refrigerator", code="OF OF", slug="samsung-refrigerator-of-of-error",
   meaning="Cooling Off Mode (OF OF, also shown as O FF or OFF OFF) — the refrigerator is in demo or shop mode, so cooling is switched off. This is not a fault and service is not required.",
   causes=["Cooling Off Mode was switched on, often by holding panel buttons during cleaning or setup",
           "The refrigerator was left in demo mode after being on display in a store"],
   checks=["Locate the top two buttons on the left side of the outside front control panel (the most common layout).",
           "Touch and hold both buttons together for 5–8 seconds, until a chime sounds.",
           "Wait a few moments and confirm the display does not return to OF OF. If it does, repeat the hold.",
           "On newer models a third button (top right of the panel) may also be needed — check your user manual for your exact model."],
   cost="$0 — no repair is needed. Cooling should resume once Cooling Off Mode is switched off.",
   pro="No pro needed for OF OF itself. Call one only if the refrigerator still does not cool after the mode is off and temperatures have had 24 hours to recover.",
   desc="Samsung refrigerator OF OF: Cooling Off (demo) mode is on, so nothing cools. Learn how to switch it off in seconds.",
   verified="8 Dec 2026"),
 # ---------------- LG REFRIGERATOR ----------------
 dict(brand="LG", appliance="Refrigerator", code="Er FF", slug="lg-refrigerator-er-ff-error",
   meaning="Freezer fan error (Er FF, also shown as E FF or F) — ice or frost buildup is preventing the freezer fan motor from turning.",
   causes=["Ice or frost around the freezer fan motor, often from a door not fully closed or an overfilled freezer",
           "A damaged or dirty door gasket letting moist air in",
           "The freezer fan motor itself has failed"],
   checks=["Move food to another refrigerator or an insulated cooler, and place dry towels on the floor around the refrigerator.",
           "Unplug the refrigerator and leave both doors fully open for at least 24 hours so the ice melts naturally — up to three days in winter. Do not use a hair dryer.",
           "Wipe away remaining moisture inside with a dry towel.",
           "Plug the refrigerator back in and allow 24–48 hours for normal temperatures. If Er FF remains after defrosting, LG advises service."],
   cost="$0 if a manual defrost clears it. Freezer fan motor replacement: roughly $250–$450 fitted.",
   pro="Call a pro if Er FF returns after a full defrost — the fan motor, or the defrost system letting ice build up, needs diagnosis.",
   desc="LG refrigerator error Er FF: ice is stopping the freezer fan. Learn the safe defrost fix and when to call for service.",
   verified="8 Dec 2026"),
 dict(brand="LG", appliance="Refrigerator", code="Er rF", slug="lg-refrigerator-er-rf-error",
   meaning="Refrigerator fan error (Er rF, also shown as E rF) — the fan motor in the refrigerator compartment is not working properly, usually because frost has built up around it.",
   causes=["Frost buildup around the refrigerator fan from doors not closing completely, hot food stored inside, or a door left open",
           "Blocked air vents inside the refrigerator compartment",
           "The refrigerator fan motor itself has failed"],
   checks=["Unplug the refrigerator (or trip its breaker) for two minutes to reset it, then restore power.",
           "If Er rF reappears, manually defrost: move the food out, empty the ice bin, unplug the unit and leave the doors open for at least eight hours with towels in and around it.",
           "Dry the inside with a towel, close the doors, plug the refrigerator back in and wait 24–48 hours for normal operation.",
           "Make sure vents are not blocked and both doors are level, aligned and closing completely; check the French-door gasket for tears."],
   cost="$0 if a reset or manual defrost clears it. Refrigerator fan motor replacement: roughly $250–$450 fitted.",
   pro="Call a pro if Er rF persists after a reset and a full manual defrost — LG advises repair service at that point.",
   desc="LG refrigerator error Er rF: the fridge fan is not working, usually frost. Learn the reset and defrost fix.",
   verified="8 Dec 2026"),
 # ---------------- REFRIGERATORS (second batch, 20 Dec 2026) ----------------
 dict(brand="Samsung", appliance="Refrigerator", code="40E", slug="samsung-refrigerator-40e-error",
   meaning="Ice room fan error (40E, also shown as 40C) — the fan that moves cold air through the ice maker compartment is not turning as it should, so ice production stops.",
   causes=["Ice or frost built up around the ice room fan, often after a door was left open or a gasket stopped sealing",
           "The ice bucket pushed in against the fan area or ice jammed around it",
           "The ice room fan motor itself has failed"],
   checks=["Write the code down first — Samsung asks owners not to unplug the refrigerator or press panel buttons just to clear a code, as that hides the clue a technician needs.",
           "Check both doors close completely and the gaskets make full contact all the way around.",
           "Take the ice bucket out, empty any jammed ice, and refit it fully — a bucket that is not inserted correctly stops the ice maker.",
           "If 40E stays, request service: Samsung lists 40E/40C among the codes to hand to a technician rather than a user fix."],
   cost="$0 if a door-seal or ice-bucket issue caused it. Ice room fan motor replacement: roughly $250–$450 fitted.",
   pro="Call a pro if 40E remains with sealing doors and a correctly fitted ice bucket — the fan motor or its circuit needs testing.",
   desc="Samsung refrigerator error 40E (40C): the ice room fan is not turning. Learn the safe checks and when to call for service.",
   verified="20 Dec 2026"),
 dict(brand="Samsung", appliance="Refrigerator", code="39E", slug="samsung-refrigerator-39e-error",
   meaning="Ice maker function error (39E, also shown as 39C) — the ice maker is not completing its cycle of filling, freezing and dropping ice. Cooling itself is usually unaffected.",
   causes=["Ice jammed in the ice maker or bucket, stopping the cycle",
           "The ice bucket not inserted correctly, or the ice maker switched off",
           "The ice maker assembly itself has failed"],
   checks=["Write the code down first — Samsung asks owners not to unplug the refrigerator or press panel buttons just to clear a code.",
           "Remove the ice bucket, clear any jammed or clumped ice, and refit the bucket fully until it seats.",
           "Confirm the ice maker is switched on at the panel and both doors close completely with sealing gaskets.",
           "If 39E returns, request service: Samsung lists 39E/39C as an ice maker function error for a technician."],
   cost="$0 if jammed ice or the bucket caused it. Ice maker assembly replacement: roughly $300–$500 fitted.",
   pro="Call a pro if 39E returns after clearing jams and refitting the bucket — the ice maker assembly likely needs replacement.",
   desc="Samsung refrigerator error 39E (39C): the ice maker is not finishing its cycle. Clear jams first, then see repair costs.",
   verified="20 Dec 2026"),
 dict(brand="LG", appliance="Refrigerator", code="Er IF", slug="lg-refrigerator-er-if-error",
   meaning="Ice maker fan error (Er IF, also shown as E IF or F1) — frost or ice buildup is stopping the fan that circulates cold air from the freezer to the ice maker.",
   causes=["Frost buildup around the ice maker fan from doors not sealing properly or a door left open",
           "Hot food stored inside, adding moisture that freezes around the fan",
           "Misaligned or uneven doors that do not close fully",
           "The ice maker fan motor itself has failed"],
   checks=["Unplug the refrigerator or turn off its circuit breaker for two minutes to reset it, then restore power and see if Er IF clears.",
           "If it reappears, manually defrost: move the food out, empty the ice bin, unplug the unit and leave the doors open for eight hours with towels inside to absorb meltwater.",
           "Dry the inside, plug the refrigerator back in and wait 24–48 hours for normal operation.",
           "Check the door seals for damage, especially on French-door models, and level the refrigerator so the doors align and close fully."],
   cost="$0 if a reset or manual defrost clears it. Ice maker fan motor replacement: roughly $250–$450 fitted.",
   pro="Call a pro if Er IF persists after a reset and a full manual defrost — LG advises repair service at that point.",
   desc="LG refrigerator error Er IF: frost is stopping the ice maker fan. Learn the reset and defrost fix step by step.",
   verified="20 Dec 2026"),
 dict(brand="LG", appliance="Refrigerator", code="Er CF", slug="lg-refrigerator-er-cf-error",
   meaning="Condenser fan error (Er CF, also shown as E CF) — the fan in the mechanical compartment at the back, which disperses heat from the compressor, is not operating, so the refrigerator struggles to shed heat.",
   causes=["The condenser fan motor itself has failed — the cause LG names first for Er CF",
           "A disconnected wire to the fan motor",
           "A problem with the main control board not driving the fan"],
   checks=["Unplug the power cord or trip the refrigerator's circuit breaker to reset it, wait about five minutes, then restore power.",
           "Note whether Er CF returns — LG says a real fault typically reappears about three hours after a reset.",
           "Keep the doors closed as much as possible meanwhile: with the condenser fan stopped, the compressor overworks and internal temperatures rise.",
           "Do not disassemble the refrigerator or replace internal parts yourself — LG warns this risks fire, electric shock and serious injury."],
   cost="Condenser fan motor replacement: roughly $250–$450 fitted. A wiring or board fault is priced after diagnosis.",
   pro="Call LG service if Er CF repeats after the reset — LG states this code requires a product inspection by a service technician.",
   desc="LG refrigerator error Er CF: the condenser fan at the back has stopped. Learn the reset test and when to call LG service.",
   verified="20 Dec 2026"),
 dict(brand="LG", appliance="Refrigerator", code="Er CO", slug="lg-refrigerator-er-co-error",
   meaning="Communication error (Er CO, also shown as E CO) — the main control board and the display are not communicating, so the refrigerator cannot reliably report or control its own operation.",
   causes=["A faulty internal component or control circuit",
           "A disconnected wire between the main board and the display",
           "A one-off electronic glitch after a power interruption"],
   checks=["Reset the refrigerator: unplug it from the wall outlet, wait about five minutes, then plug it back in.",
           "Check whether Er CO has cleared and the display responds normally.",
           "If the code returns, use the refrigerator as little as possible and contact LG Customer Support — LG lists Er CO among internal-component errors needing service.",
           "Do not disassemble the refrigerator or replace internal parts yourself — LG warns this risks fire, electric shock and serious injury."],
   cost="$0 if the reset clears a one-off glitch. Board or wiring repair: roughly $300–$600 fitted, priced after diagnosis.",
   pro="Call LG service if Er CO remains after the reset — a faulty circuit or disconnected wire needs a technician's inspection.",
   desc="LG refrigerator error Er CO: the main board and display lost communication. Try the reset, then see when to call LG.",
   verified="20 Dec 2026"),
 # ---------------- OVENS (first batch, 8 Dec 2026) ----------------
 dict(brand="Samsung", appliance="Oven", code="C-20", slug="samsung-oven-c-20-error",
   meaning="Sensor malfunction (shown as C-20, C-21 or C-22 depending on the model) — the oven's temperature sensor is not reporting correctly, so the oven cannot trust its own temperature reading.",
   causes=["Failed oven temperature sensor",
           "Loose or damaged sensor wiring or connector",
           "Control board misreading the sensor",
           "A one-off electronic glitch after a power interruption"],
   checks=["Turn the oven off, then restart it and try the same cooking function again.",
           "If C-20 returns, switch the oven off at the breaker (or unplug it) for at least 30 seconds, then reconnect the power and test again, as Samsung advises.",
           "Note whether the code appears immediately at switch-on or only once the oven starts heating — tell the technician, as it helps narrow down sensor versus board.",
           "Do not keep cooking with C-20 showing: if the sensor reading is wrong, the real oven temperature may be far from the set temperature."],
   cost="Temperature sensor replacement: roughly $120–$220 fitted. Control board: roughly $250–$500 fitted.",
   pro="Call a pro if C-20 returns after the 30-second power reset — sensor and wiring testing needs a multimeter and the part must match your model.",
   desc="Samsung oven error C-20: a temperature sensor malfunction. Learn the safe reset Samsung advises and when to call for service.",
   diff="Moderate DIY", verified="8 Dec 2026"),
 dict(brand="LG", appliance="Oven", code="F9", slug="lg-oven-f9-error",
   meaning="Oven not heating (F9, also shown as F-9) — the oven is not heating as expected. On electric ranges LG describes this as the oven failing to reach 150°F (about 65°C) within five minutes of preheating.",
   causes=["Failed bake heating element (electric ranges)",
           "Relay board or a loose connection stopping power reaching the element",
           "Interrupted gas supply (gas ranges)",
           "Igniter not working, so the gas oven never lights"],
   checks=["Press Clear/Off (or turn the oven knob to OFF), close the door, then select Bake, set a temperature and press Start — check no delayed-start or lockout setting is active.",
           "Check the range's circuit breaker is on. If it has tripped, reset it once only; if it trips again, leave the range off and arrange an inspection.",
           "On a gas range with no smell of gas, check only an easily accessible gas shut-off valve against your manual — do not move the range or handle gas connections.",
           "Reset once: switch the breaker off for five minutes, then back on, and try one empty test preheat with the door closed. If F9 returns or the oven still does not heat, turn it off rather than repeating resets."],
   cost="Heating element: roughly $120–$250 fitted. Gas igniter: roughly $150–$300 fitted. Relay/control board: roughly $250–$500 fitted.",
   pro="Call a pro if F9 returns after one reset and test preheat — element, igniter and relay testing involves live circuits and, on gas models, the gas supply.",
   desc="LG oven error F9 (F-9): the oven is not heating. Learn the likely causes, safe checks, and when to call a technician.",
   diff="Pro recommended", verified="8 Dec 2026"),
 dict(brand="GE", appliance="Oven", code="F3", slug="ge-oven-f3-error",
   meaning="Oven temperature sensor fault (F3) — GE says this code usually means the oven sensor needs to be replaced, so the control cannot read the oven temperature correctly.",
   causes=["Failed oven temperature sensor (the usual cause)",
           "Damaged or disconnected sensor wiring",
           "Control board fault misreading a good sensor (less common)"],
   checks=["Note the code, then switch the range or wall oven off at the circuit breaker or fuse for a minute or two — GE says this sometimes clears a fault code.",
           "Switch the power back on and try Bake once. If F3 returns, do not keep resetting it.",
           "GE recommends leaving the oven off at the breaker until it has been serviced; the surface units may be used in the meantime, switching the breaker off again afterwards.",
           "Do not cook with F3 showing — without a trustworthy sensor the oven can run far hotter or cooler than set."],
   cost="Oven temperature sensor replacement: roughly $120–$220 fitted. Control board: roughly $250–$500 fitted.",
   pro="Call a pro in most cases — GE treats F3 as a service code, and confirming sensor versus wiring versus board needs resistance testing.",
   desc="GE oven error F3: the oven temperature sensor usually needs replacing. Learn the safe reset to try first and repair costs.",
   diff="Pro recommended", verified="8 Dec 2026"),
 dict(brand="Whirlpool", appliance="Oven", code="F2E1", slug="whirlpool-oven-f2e1-error",
   meaning="Stuck keypad (F2E1) — the main control has detected a keypad pressed for an extended period, as if a key is being held down or is shorted.",
   causes=["A key held down too long, or something resting against the panel",
           "Moisture or food residue on the touch panel registering as a press",
           "Failed keypad (membrane switch) shorting internally",
           "Keypad cable or main control fault (less common)"],
   checks=["Make sure nothing is pressing against the control panel, and release any key you were holding.",
           "With the oven off and cool, wipe the panel gently with a soft, slightly damp cloth and dry it fully.",
           "Cycle the power: switch the oven off at the breaker (or unplug it), wait 30 seconds, then restore power, as Whirlpool's tech sheet advises.",
           "Wait two minutes without touching the keypad. If F2E1 does not return, it was likely a held key or residue; if it returns, the keypad itself has usually failed."],
   cost="$0 if it was a held key or residue. Keypad or control replacement: roughly $250–$500 fitted.",
   pro="Call a pro if F2E1 returns after the power cycle with a clean, dry panel — Whirlpool's procedure at that point is keypad replacement.",
   desc="Whirlpool oven error F2E1: a stuck keypad. Learn the power-cycle fix Whirlpool advises and when the keypad needs replacing.",
   diff="Moderate DIY", verified="8 Dec 2026"),
 dict(brand="Frigidaire", appliance="Oven", code="F30", slug="frigidaire-oven-f30-error",
   meaning="Open probe (F30) on electric ranges and cooktops — the oven temperature probe circuit is open, so the control is getting no temperature reading from the probe.",
   causes=["Failed oven temperature probe (open circuit)",
           "Probe wiring disconnected or damaged",
           "Control board fault (less common)"],
   checks=["Reset the range by disconnecting the power for up to 30 seconds — unplug it or flip the circuit breaker off and back on, as Frigidaire advises.",
           "Restore power and try Bake once, watching whether F30 returns straight away or only as the oven heats.",
           "If the range was installed within the past 30 days, Frigidaire directs you back to your installer to resolve it.",
           "Do not keep cooking with F30 showing — with no probe reading the oven cannot regulate its temperature."],
   cost="Temperature probe replacement: roughly $120–$220 fitted. Control board: roughly $250–$500 fitted.",
   pro="Call a pro if F30 returns after the power reset — probe and wiring continuity testing decides which part has failed.",
   desc="Frigidaire oven error F30: open temperature probe. Learn the reset Frigidaire advises, likely causes and repair costs.",
   diff="Moderate DIY", verified="8 Dec 2026"),
 # ---------------- OVENS (second batch, 22 Dec 2026) ----------------
 dict(brand="Samsung", appliance="Oven", code="C-d0", slug="samsung-oven-c-d0-error",
   meaning="Button problem (C-d0) — Samsung displays this code when a button is pressed and held for a period of time, so the control reads a key as stuck down.",
   causes=["Water or grease on or around the buttons registering as a press",
           "A button held down too long, or something resting against the panel",
           "A worn touch panel or key membrane shorting internally",
           "Control board fault (less common)"],
   checks=["Make sure nothing is pressing against the control panel, and release any button you were holding.",
           "Clean the buttons and make sure there is no water on or around them, as Samsung advises, then dry the panel fully.",
           "Turn the oven off and try again. If C-d0 returns on a clean, dry panel, switch the power off at the breaker for at least 30 seconds, reconnect, and test once more.",
           "Note which button area seems affected — it helps the technician tell a panel fault from a board fault."],
   cost="$0 if cleaning and drying the panel clears it. Touch panel or control replacement: roughly $250–$500 fitted.",
   pro="Call a pro if C-d0 returns after cleaning, drying and one power reset — the touch panel itself has usually failed.",
   desc="Samsung oven error C-d0: a button problem. Learn the clean-and-dry fix Samsung advises and when the panel needs service.",
   diff="Easy DIY", verified="22 Dec 2026"),
 dict(brand="Samsung", appliance="Oven", code="C-F0", slug="samsung-oven-c-f0-error",
   meaning="Communication error (C-F0) — there is no communication between the main PCB and the sub PCB, so the oven's control boards cannot talk to each other.",
   causes=["A one-off electronic glitch after a power interruption",
           "Loose or damaged wiring or connector between the main and sub boards",
           "Failed main PCB or sub PCB"],
   checks=["Turn the oven off, then restart it and try the same cooking function again.",
           "If C-F0 continues, turn off the power for 30 seconds or more — at the breaker or by unplugging — then reconnect and test again, as Samsung advises.",
           "Do not keep resetting if the code returns every time; note whether it appears at switch-on or only when cooking starts, and tell the technician.",
           "Do not open the control panel yourself — board and wiring testing is service work."],
   cost="$0 if the reset clears a one-off glitch. Board or wiring repair: roughly $300–$600 fitted, priced after diagnosis.",
   pro="Call Samsung service if C-F0 returns after the 30-second power reset — a board or wiring fault needs a technician's inspection.",
   desc="Samsung oven error C-F0: the main and sub boards lost communication. Try Samsung's reset, then see when to call service.",
   diff="Moderate DIY", verified="22 Dec 2026"),
 dict(brand="GE", appliance="Oven", code="F2", slug="ge-oven-f2-error",
   meaning="Oven too hot (F2, also shown as F20) — GE says that for an unknown reason the oven temperature has exceeded a preset threshold, so the control shut the oven down.",
   causes=["Failed oven temperature sensor reading low, so the oven keeps heating",
           "A relay or electronic control fault keeping the element or igniter on",
           "A one-off control glitch (only if it never returns)"],
   checks=["Turn the oven off and let it cool completely. If it is far hotter than set, or still heating with nothing set, switch it off at the circuit breaker and leave it off.",
           "Once cool, GE's reset is to switch the breaker or fuse off for a minute or two, then back on — this sometimes clears a fault code.",
           "Try one empty test bake at a moderate temperature and watch it. If F2 returns, or the oven runs hotter than set, switch it off at the breaker and do not use it until serviced.",
           "GE recommends leaving the oven off at the breaker until it has been serviced; the surface units may be used in the meantime, switching the breaker off again afterwards."],
   cost="Oven temperature sensor replacement: roughly $120–$220 fitted. Relay or electronic control: roughly $250–$500 fitted.",
   pro="Call a pro if F2 returns even once after cooling and one reset — an oven that overheats is a safety fault, not a wait-and-see code.",
   desc="GE oven error F2 (F20): the oven got hotter than its limit. Learn the safe cool-down and reset, and when to call a pro.",
   diff="Pro recommended", verified="22 Dec 2026"),
 dict(brand="Whirlpool", appliance="Oven", code="F3E0", slug="whirlpool-oven-f3e0-error",
   meaning="Main oven sensor open or shorted (F3E0) — the control is reading an oven temperature above 995°F (535°C) or below 0°F (-18°C), which means the temperature sensor circuit has failed rather than the oven truly being that hot or cold.",
   causes=["Failed oven temperature sensor (open or shorted)",
           "Sensor wiring disconnected, loose or damaged",
           "Main control board misreading a good sensor (less common)"],
   checks=["Note the code, then cycle the power: switch the oven off at the breaker (or unplug it), wait 30 seconds, then restore power.",
           "Try Bake once and watch the first minute — Whirlpool's tech sheet says F3E0 typically appears within 20 seconds of activating a cook or clean function.",
           "If F3E0 returns, do not keep cooking with it: without a trustworthy sensor reading the oven cannot regulate its temperature.",
           "Tell the technician whether the code appears immediately or only as the oven heats — it helps narrow down sensor versus wiring versus board."],
   cost="Oven temperature sensor replacement: roughly $120–$220 fitted. Harness or control board: roughly $250–$500 fitted.",
   pro="Call a pro if F3E0 returns after the power cycle — confirming sensor versus wiring versus board needs resistance testing (about 1000–1200 ohms at room temperature).",
   desc="Whirlpool oven error F3E0: the oven sensor is open or shorted. Learn the safe reset and what the repair usually costs.",
   diff="Moderate DIY", verified="22 Dec 2026"),
 dict(brand="Frigidaire", appliance="Oven", code="F10", slug="frigidaire-oven-f10-error",
   meaning="Thermal runaway (F10) on electric ranges and cooktops — Frigidaire lists F10 as the oven detecting higher-than-normal temperatures, a built-in safety alert that stops cooking.",
   causes=["Failed oven temperature probe reading low, so the oven keeps heating",
           "A relay on the electronic oven control stuck closed",
           "Control board fault (less common)"],
   checks=["Turn the oven off and let it cool completely. If it is far hotter than set or still heating with nothing set, switch it off at the circuit breaker and leave it off.",
           "Once cool, reset the range by disconnecting the power for up to 30 seconds — unplug it or flip the circuit breaker off and back on, as Frigidaire advises.",
           "Try one empty test bake at a moderate temperature and watch it. If F10 returns, or the oven runs hotter than set, switch it off at the breaker and do not use it until serviced.",
           "If the range was installed within the past 30 days, Frigidaire directs you back to your installer to resolve it."],
   cost="Temperature probe replacement: roughly $120–$220 fitted. Electronic oven control: roughly $250–$500 fitted.",
   pro="Call a pro if F10 returns even once after cooling and one reset — thermal runaway is a safety fault, not a wait-and-see code.",
   desc="Frigidaire oven error F10: thermal runaway, the oven is too hot. Learn the safe cool-down and reset Frigidaire advises.",
   diff="Pro recommended", verified="22 Dec 2026"),
 # ---------------- AIR CONDITIONERS (first batch, 10 Dec 2026) ----------------
 dict(brand="LG", appliance="Air Conditioner", code="CH05", slug="lg-air-conditioner-ch05-error",
   meaning="Communication error (CH05, also shown as CH53 or E0 on some models) — the indoor and outdoor units have lost communication, so the system stops to protect itself.",
   causes=["A temporary communication or power glitch",
           "Faulty or loose wiring or a loose connector between the indoor and outdoor units",
           "No power reaching the outdoor unit",
           "A main circuit board fault in one of the units"],
   checks=["If CH05 appeared shortly after installation, contact your installer first — LG says it often points to a loose connection made during installation.",
           "Reset once, as LG advises: unplug the air conditioner or turn its circuit breaker off, wait about five minutes, then restore power.",
           "Check the air conditioner's breaker has not tripped, and that nothing has knocked the outdoor unit's power off.",
           "Do not open either unit or touch the wiring between them — that cable carries mains power as well as the signal."],
   cost="$0 if the five-minute reset clears it. Wiring or connector repair: roughly $200–$450. Control board replacement: roughly $450–$900 fitted.",
   pro="Call a pro if CH05 returns after the reset — LG advises stopping use and requesting service, as the wiring and boards need testing.",
   desc="LG air conditioner error CH05: indoor and outdoor units lost communication. Learn the reset LG advises and repair costs.",
   diff="Moderate DIY", verified="10 Dec 2026"),
 dict(brand="LG", appliance="Air Conditioner", code="CH07", slug="lg-air-conditioner-ch07-error",
   meaning="Different operation mode error (CH07, also shown as CH-07) — on a multi-split system, one indoor unit is set to cooling while another is set to heating, and a single outdoor unit cannot do both at once.",
   causes=["Indoor units on the same outdoor unit set to different modes — one cooling, another heating",
           "A unit left in heat mode from a cold morning while others were switched to cool"],
   checks=["Check every indoor unit connected to the same outdoor unit and set them all to the same mode — all cooling or all heating, with no exceptions, as LG advises.",
           "If the code stays, trip the air conditioner's circuit breaker, wait about three minutes, then reset it, as LG advises.",
           "On restarting, start each indoor unit one by one with the Mode button and set every one to cooling or every one to heating."],
   cost="$0 in almost every case — CH07 is a settings clash, not a failed part. A service visit to confirm, if needed: roughly $75–$150.",
   pro="Call a pro only if CH07 returns with every indoor unit confirmed in the same mode — then the mode signal or a board needs checking.",
   desc="LG air conditioner error CH07: indoor units set to different modes. Learn the free settings fix LG advises.",
   diff="Easy DIY", verified="10 Dec 2026"),
 dict(brand="Samsung", appliance="Air Conditioner", code="E101", slug="samsung-air-conditioner-e101-error",
   meaning="Communication error (E101, shown as C101 on newer models) — the indoor unit is receiving no communication from the outdoor unit, so operation stops.",
   causes=["No power reaching the outdoor unit",
           "Damaged, loose or incorrectly connected power or communication cable between the units",
           "A failed control board in the indoor or outdoor unit",
           "A temporary power glitch"],
   checks=["Check the air conditioner's circuit breaker is on and has not tripped.",
           "Reset once: turn the breaker off, wait a few minutes, then turn it back on and try cooling again.",
           "If E101 appeared right after installation or other electrical work, tell the installer — crossed power and communication wires are a known cause.",
           "Do not open the units or touch the interconnecting cable — it carries mains power."],
   cost="$0 if a reset clears it. Cable or connector repair: roughly $200–$450. Control board replacement: roughly $450–$900 fitted.",
   pro="Call a pro if E101 returns after one reset — Samsung's own checks are the interconnecting cable and the two control boards, which need a technician.",
   desc="Samsung air conditioner error E101 (C101): indoor and outdoor units lost communication. Learn safe checks and costs.",
   diff="Moderate DIY", verified="10 Dec 2026"),
 dict(brand="Samsung", appliance="Air Conditioner", code="E121", slug="samsung-air-conditioner-e121-error",
   meaning="Indoor temperature sensor error (E121, shown as C121 on newer models, or as E1/C1 alternating with 21 on two-character displays) — the room temperature sensor is shorted or open, so the unit cannot read the room temperature.",
   causes=["Failed indoor (room) temperature sensor — short circuit or open circuit",
           "Sensor disconnected or its connector loose",
           "Control board misreading the sensor"],
   checks=["Reset once: turn the breaker off, wait a few minutes, then turn it back on and see whether E121 returns.",
           "Clean the air filters and make sure nothing blocks the indoor unit's air inlet — poor airflow makes temperature readings unreliable.",
           "Note whether the code appears immediately at switch-on or only after running — tell the technician, as it helps separate sensor from board.",
           "Do not open the indoor unit to reach the sensor — it sits next to mains wiring."],
   cost="Temperature sensor replacement: roughly $150–$350 fitted. Control board: roughly $450–$900 fitted.",
   pro="Call a pro if E121 returns after the reset — the sensor and its wiring need resistance testing and the replacement must match your model.",
   desc="Samsung air conditioner error E121 (C121): room temperature sensor fault. Learn safe checks and repair costs.",
   diff="Pro recommended", verified="10 Dec 2026"),
 dict(brand="Daikin", appliance="Air Conditioner", code="U4", slug="daikin-air-conditioner-u4-error",
   meaning="Transmission failure (U4) — Daikin's code for a failure of transmission between the indoor unit and the outdoor unit, so the two halves of the system cannot talk and operation stops.",
   causes=["No power to the outdoor unit",
           "Transmission wiring between the units disconnected, shorted or wrongly wired",
           "A defective indoor or outdoor unit circuit board",
           "A temporary power disturbance"],
   checks=["Check the air conditioner's dedicated circuit breaker is on and has not tripped.",
           "Reset once as Daikin advises for a flashing operation lamp: turn the air conditioner off, switch its breaker off for twenty minutes, then switch the breaker back on and restart.",
           "Make sure nothing blocks the indoor or outdoor unit's air inlet or outlet, and that the filters are clean.",
           "Do not open either unit or touch the wiring between them."],
   cost="$0 if the breaker reset clears it. Wiring repair: roughly $200–$450. Circuit board replacement: roughly $450–$900 fitted.",
   pro="Call a pro if U4 returns after the reset — Daikin directs owners to their dealer, as the transmission wiring and boards need testing.",
   desc="Daikin air conditioner error U4: indoor and outdoor units lost transmission. Learn the reset Daikin advises and costs.",
   diff="Moderate DIY", verified="10 Dec 2026"),
 # ---------------- AIR CONDITIONERS (famous remainder, 24 Dec 2026) ----------------
 dict(brand="LG", appliance="Air Conditioner", code="CH01", slug="lg-air-conditioner-ch01-error",
   meaning="Sensor error (CH01) — LG groups CH01 with its sensor codes: the air conditioner has detected a problem with a temperature or pipe sensor, so it stops rather than run on readings it cannot trust.",
   causes=["Faulty indoor temperature or pipe sensor",
           "Sensor loose or disconnected from its connector",
           "Main circuit board misreading the sensor",
           "A temporary electrical issue"],
   checks=["Reset once, as LG advises: unplug the air conditioner or turn its circuit breaker off, wait about five minutes, then restore power.",
           "Clean the air filters and make sure nothing blocks the indoor unit's air inlet — poor airflow makes sensor readings unreliable.",
           "Note whether CH01 appears immediately at switch-on or only after running, and tell the technician — it helps separate sensor from board.",
           "Do not disassemble the air conditioner or replace internal parts yourself — LG warns this risks fire, electric shock and serious injury."],
   cost="$0 if the five-minute reset clears it. Temperature sensor replacement: roughly $150–$350 fitted. Control board: roughly $450–$900 fitted.",
   pro="Call a pro if CH01 returns after the reset — LG advises stopping use and requesting service, as the sensor and board need testing.",
   desc="LG air conditioner error CH01: temperature sensor problem. Learn the reset LG advises and repair costs.",
   diff="Pro recommended", verified="24 Dec 2026"),
 dict(brand="LG", appliance="Air Conditioner", code="CH32", slug="lg-air-conditioner-ch32-error",
   meaning="Low refrigerant error (CH32, in the same LG group as CH33, CH36, CH38 and F4) — the system is short of refrigerant gas, so cooling fades and the air conditioner stops to protect the compressor.",
   causes=["Refrigerant leak, often at a flare joint or valve made during installation",
           "Undercharged system from installation",
           "Compressor, drive or protection-circuit fault in the outdoor unit",
           "A temporary power issue"],
   checks=["If CH32 appeared shortly after installation, contact your installer first — LG says it often points to a refrigerant leak from the installation.",
           "Reset once, as LG advises: unplug the air conditioner or turn its circuit breaker off, wait about five minutes, then restore power.",
           "Check the symptoms LG lists for low refrigerant: the outdoor unit runs and airflow is strong, but the air is not cold. Ice on the indoor coil or pipes points the same way.",
           "Do not keep running the unit to force cooling, and never add refrigerant yourself — the leak must be found and repaired first, by a licensed technician."],
   cost="Leak repair and recharge: roughly $250–$600 depending on leak location. Compressor or drive-board fault: roughly $600–$1,500 fitted.",
   pro="Call a pro if CH32 returns after one reset — LG advises stopping use and contacting support; refrigerant work is licensed work, not DIY.",
   desc="LG air conditioner error CH32: low refrigerant, weak cooling. Learn the checks LG advises and repair costs.",
   diff="Pro recommended", verified="24 Dec 2026"),
 dict(brand="Samsung", appliance="Air Conditioner", code="E154", slug="samsung-air-conditioner-e154-error",
   meaning="Indoor fan error (E154, shown as C154 on newer models, or as E1/C1 alternating with 54 on two-character displays) — the indoor fan is not rotating, so the unit stops to protect the coil and electronics.",
   causes=["Defective indoor fan motor",
           "Defective fan capacitor (Samsung's stated cause on older models)",
           "Fan blade obstructed or jammed",
           "Control board (PBA) fault, or overvoltage protection after a voltage surge"],
   checks=["Turn the air conditioner off, wait a few seconds, then turn it on again, as Samsung advises — an intermittent C154 can be overvoltage protection, not a failed part.",
           "With the power off at the breaker, look through the outlet flap: nothing should block the fan blade, and the filters should be clean.",
           "Watch the timing: if E154 returns within about ten seconds of every restart, Samsung says the fan motor or board has failed and the unit cannot recover on its own.",
           "Do not open the indoor unit to reach the motor or capacitor — both sit next to mains wiring."],
   cost="$0 if a restart clears an intermittent code. Fan capacitor: roughly $120–$250 fitted. Fan motor: roughly $300–$600 fitted. Control board: roughly $450–$900 fitted.",
   pro="Call a pro if E154 returns immediately after restarting — Samsung directs owners to authorized service for fan motor or board replacement.",
   desc="Samsung air conditioner error E154 (C154): indoor fan not rotating. Learn safe checks and repair costs.",
   diff="Pro recommended", verified="24 Dec 2026"),
 dict(brand="Samsung", appliance="Air Conditioner", code="E554", slug="samsung-air-conditioner-e554-error",
   meaning="Refrigerant leakage error (E554, shown as C554 on newer models) — Samsung's manual defines E554 as refrigerant leakage detected a second time, meaning the system has confirmed it is losing gas and stops to protect the compressor.",
   causes=["Refrigerant leak at a flare joint, valve or coil",
           "Undercharged system from installation",
           "Damaged or corroded refrigerant piping"],
   checks=["Stop running the air conditioner — running short of refrigerant overheats the compressor, and E554 already means the leak was detected twice.",
           "If E554 appeared shortly after installation, contact your installer first; leaks at joints made during installation are the most common source.",
           "Note the signs for the technician: weak cooling before the code, ice on the indoor coil or pipes, or hissing near a joint. Do not touch the pipes or valves.",
           "Never add refrigerant yourself — the leak must be located and repaired before any recharge, by a licensed technician."],
   cost="Leak repair and recharge: roughly $250–$600 depending on leak location. Coil replacement, if the leak is in a coil: roughly $700–$1,500 fitted.",
   pro="Call a pro for E554 in every case — it is a confirmed refrigerant leak, and refrigerant handling is licensed work.",
   desc="Samsung air conditioner error E554 (C554): refrigerant leakage confirmed. Learn what to do and repair costs.",
   diff="Pro recommended", verified="24 Dec 2026"),
 dict(brand="Daikin", appliance="Air Conditioner", code="U0", slug="daikin-air-conditioner-u0-error",
   meaning="Refrigerant shortage (U0) — Daikin's operation manual lists U0 as refrigerant shortage: the system does not have enough refrigerant gas, so cooling fails and operation stops to protect the compressor.",
   causes=["Refrigerant leak, often at a flare joint or valve made during installation",
           "Refrigerant piping clogged or restricted",
           "Defective thermistor or low-pressure sensor misreading the system",
           "Defective outdoor unit main circuit board"],
   checks=["Stop running the air conditioner — running short of refrigerant overheats the compressor.",
           "If U0 appeared shortly after installation, contact your installer first; Daikin directs owners to their dealer for this code.",
           "Note the signs for the technician: weak cooling before the code, ice on the indoor coil or pipes, or hissing near a joint. Do not touch the pipes or valves.",
           "Never add refrigerant yourself — the shortage's cause must be found and repaired before any recharge, by a licensed technician."],
   cost="Leak repair and recharge: roughly $250–$600 depending on leak location. Sensor replacement: roughly $200–$450 fitted. Outdoor board: roughly $450–$900 fitted.",
   pro="Call a pro for U0 in every case — Daikin directs owners to their dealer, and refrigerant work is licensed work, not DIY.",
   desc="Daikin air conditioner error U0: refrigerant shortage, weak cooling. Learn what to do and repair costs.",
   diff="Pro recommended", verified="24 Dec 2026"),
 # ---------------- BOSCH WASHER (famous batch, 13 Dec 2026) ----------------
 dict(brand="Bosch", appliance="Washer", code="E18", slug="bosch-washer-e18-error",
   meaning="Drain error (E18, also shown as F18 or d02 on some models) — the washer cannot pump the water out, and water is often left sitting in the drum.",
   causes=["Blocked drain pump or pump filter (coins, buttons and lint collect there — the most common cause)",
           "Kinked or blocked drain hose, or a blocked siphon/standpipe",
           "Drain pump impeller jammed or pump motor failed"],
   checks=["Close the water tap, switch the washer off and pull out the main plug, as Bosch advises. The water inside may be very hot — take care against scalding.",
           "Drain the remaining water through the emergency drain hose behind the service flap into a shallow container, then slowly unscrew the pump cover.",
           "Clean the pump interior, the pump cover thread and the pump housing; the impeller wheel must turn freely.",
           "Check the drain hose is installed without kinks; if needed, loosen the clip at the siphon, clean the hose and siphon spigot, then reconnect and check for leaks.",
           "Pour about 1 litre of water into the detergent drawer, check for leaks, and run the Drain programme."],
   cost="$0 if cleaning the pump or hose clears it. Drain pump replacement: roughly $150–$300 fitted.",
   pro="Call a pro if E18 returns with a clean pump and a clear hose — Bosch points to a defective pump, which needs testing and a model-matched part.",
   desc="Bosch washing machine error E18 (F18): not draining, water left in the drum. Learn Bosch's pump and hose checks and costs.",
   diff="Moderate DIY", verified="13 Dec 2026"),
 dict(brand="Bosch", appliance="Washer", code="E17", slug="bosch-washer-e17-error",
   meaning="Water supply error (E17, also shown as F17) — Bosch's wording is \"water supply time exceeded\": the washer did not fill with enough water in the allowed time.",
   causes=["Water tap closed or not fully open",
           "Blocked mesh filters in the water inlet connection or AquaStop hose",
           "Kinked inlet hose or household water pressure too low",
           "Failed inlet valve (less common)"],
   checks=["Open the water tap fully, as Bosch advises for E17, and confirm water flows at a nearby tap.",
           "Turn the tap off, remove the inlet hose from the tap and clean the filter with a small brush. Never immerse an AquaStop device in water — it contains an electric valve.",
           "On models without AquaStop, also remove the hose at the back of the washer, pull out the inlet filter with pliers and clean it.",
           "Reconnect the hose, check for leaks, straighten any kinks, and check pressure: about 10 litres per minute should flow from the fully open tap.",
           "Restart the programme. If E17 returns with good pressure and clean filters, the inlet valve is the likely fault."],
   cost="$0 for tap, filter or hose fixes. Inlet valve replacement: roughly $150–$300 fitted. Low household pressure needs a plumber, not a washer part.",
   pro="Call a pro if E17 returns after the tap, filters and pressure check out — Bosch directs owners to customer service at that point.",
   desc="Bosch washing machine error E17 (F17): water supply time exceeded. Learn the tap, filter and pressure checks Bosch advises.",
   diff="Easy DIY", verified="13 Dec 2026"),
 dict(brand="Bosch", appliance="Washer", code="E16", slug="bosch-washer-e16-error",
   meaning="Door error (E16, also shown as F16) — Bosch's wording is \"door open\": the washer does not detect the door as closed and locked, so the programme will not start.",
   causes=["Door not fully closed, or laundry trapped between the door and the housing/seal",
           "Drum overloaded so the door cannot close properly",
           "Worn or damaged door latch, strike or lock assembly"],
   checks=["Open the door, check nothing is trapped in the rubber seal, and close it firmly until it clicks, as Bosch advises.",
           "If the drum is packed full, remove a few items so the door can close without force.",
           "Press Start/Reload again and listen for the lock engaging.",
           "Inspect the door catch for cracks or looseness. If the door visibly closes but E16 stays, the lock assembly has usually failed."],
   cost="$0 if it was trapped laundry or an overloaded drum. Door lock replacement: roughly $150–$280 fitted.",
   pro="Call a pro if E16 stays with the door firmly closed and nothing trapped — Bosch directs owners to customer service, as the lock needs testing.",
   desc="Bosch washing machine error E16 (F16): door open or not locked. Learn the seal and latch checks and repair costs.",
   diff="Easy DIY", verified="13 Dec 2026"),
 dict(brand="Bosch", appliance="Washer", code="E23", slug="bosch-washer-e23-error",
   meaning="AquaStop activated (E23, also shown as F23) — Bosch's leak-protection system has triggered, which means water has been detected where it should not be, usually in the base of the machine.",
   causes=["An internal leak (hose, pump seal, door seal or dispenser) letting water into the base",
           "Excess foam from too much detergent overflowing into the base",
           "A faulty AquaStop valve or base float sensor"],
   checks=["Turn off the water tap and switch the washer off — do not keep running it with E23 showing.",
           "Check the floor and the supply and drain hoses for visible leaks, and look for foam residue if too much detergent was used.",
           "Do not simply reset and rerun: the water in the base and its source must be found first.",
           "Note whether the code appeared during filling, washing or draining — tell the technician, as it narrows down the leak."],
   cost="Depends on the leak: a hose or seal repair is roughly $150–$350 fitted; pump or tub work can cost more. Diagnosis comes first.",
   pro="Call a pro for E23 — Bosch states this fault cannot be rectified by the owner and directs you to customer service for a service appointment.",
   desc="Bosch washing machine error E23 (F23): AquaStop activated, water in the base. Learn why Bosch says to book service.",
   diff="Pro recommended", verified="13 Dec 2026"),
 dict(brand="Bosch", appliance="Washer", code="E19", slug="bosch-washer-e19-error",
   meaning="Heating error (E19, also shown as F19) — Bosch's wording is \"heating time exceeded\": the water did not reach the target temperature in the allowed time.",
   causes=["Failed heating element (the most common cause)",
           "Faulty temperature sensor (NTC) misreading the water temperature",
           "Heavy limescale on the element slowing heating",
           "Wiring or control board fault in the heating circuit"],
   checks=["Note whether E19 appears only on hot programmes while cold washes complete — that pattern points at the heating circuit.",
           "Try one reset: switch off, unplug for a few minutes, then run a warm programme and see whether E19 returns.",
           "Do not open the machine to reach the element — it sits in the tub next to mains wiring and water.",
           "Tell the technician the programme and temperature at which E19 appears; it helps separate element from sensor."],
   cost="Heating element replacement: roughly $180–$350 fitted. Temperature sensor: roughly $130–$250 fitted.",
   pro="Call a pro for E19 — Bosch states this fault cannot be rectified by the owner; element and sensor need resistance testing.",
   desc="Bosch washing machine error E19 (F19): heating time exceeded. Learn likely causes, safe checks and repair costs.",
   diff="Pro recommended", verified="13 Dec 2026"),
 # ---------------- GE WASHER (famous batch, 27 Dec 2026) ----------------
 dict(brand="GE", appliance="Washer", code="E22", slug="ge-washer-e22-error",
   meaning="Fill timeout (E22) — GE's service fault table defines E22 as no fill or slow fill: the washer did not fill with water within eight minutes, so the control stopped the cycle. On newer GE models the same fault may show as a water-supply message instead.",
   causes=["Water supply valves closed or not fully open (GE's first check)",
           "Kinked or obstructed inlet hoses behind the washer",
           "Blocked screens where the inlet hoses connect to the water valve",
           "Failed solenoid water valve (GE's conclusion if the checks above do not clear it)"],
   checks=["Make sure both manual water supply valves are fully open, as GE advises first for E22, and confirm water flows at a nearby tap.",
           "Pull the washer out carefully and inspect the inlet hoses for kinks or obstructions; straighten any hose crushed behind the machine.",
           "Turn the water off, unscrew the inlet hoses at the back of the washer, and clean the mesh screens in the valve inlets — sediment collects there.",
           "Reconnect the hoses hand-tight plus a quarter turn, turn the water back on, check for leaks, and restart the cycle."],
   cost="$0 for valve, hose or screen fixes. Inlet water valve replacement: roughly $150–$300 fitted.",
   pro="Call a pro if E22 returns with the valves open, hoses clear and screens clean — GE points to the solenoid water valve, which needs testing and a model-matched part.",
   desc="GE washing machine error E22: fill timeout, no or slow water fill. Learn GE's valve, hose and screen checks and repair costs.",
   diff="Easy DIY", verified="27 Dec 2026"),
 dict(brand="GE", appliance="Washer", code="E23", slug="ge-washer-e23-error",
   meaning="Flood protect drain (E23) — GE's service fault table defines E23 as the pressure switch's foam (overflow) contacts closing while the washer is idle: the control sensed water where there should be none and drained as a safeguard. It is not a drain timeout — that is E31.",
   causes=["A water valve letting water in while the washer should be idle",
           "Faulty pressure switch foam contacts reporting a false overflow",
           "An off-balance load with heavy vibration — GE notes this alone can set E23",
           "Excess suds from too much detergent tripping the foam contacts"],
   checks=["Retry once before anything else — GE explicitly advises this, because heavy vibration from an off-balance load can cause E23 with no failed part. Redistribute the load and run Drain + Spin.",
           "Check for a real leak: look under and behind the washer, and watch whether water keeps entering with the machine off. If it does, close both water valves.",
           "Use only HE detergent and the amount the load needs — excess suds can trip the foam contacts.",
           "Unplug the washer for a few minutes, restore power, and note whether E23 returns immediately at idle or only during a cycle; tell the technician which."],
   cost="$0 if a retry with a balanced load clears it. Pressure switch replacement: roughly $150–$300 fitted. Water valve: roughly $150–$300 fitted.",
   pro="Call a pro if E23 returns at idle with no leak and a balanced load — GE's checks then test the water valves and the pressure switch foam contacts, which need a meter.",
   desc="GE washing machine error E23: flood protect drain, water sensed where it should not be. Learn GE's retry advice and repair costs.",
   diff="Moderate DIY", verified="27 Dec 2026"),
 dict(brand="GE", appliance="Washer", code="E30", slug="ge-washer-e30-error",
   meaning="Drain pump not present (E30) — GE's service fault table defines E30 as drain problems with no electrical signal from the drain pump: the control cannot detect the pump at all, so the washer will not drain.",
   causes=["Drain pump motor failed or open-circuit (GE's stated check)",
           "Pump stalled by a foreign object jammed in the impeller",
           "No power reaching the pump — wiring or control fault",
           "Pump connector loose or corroded"],
   checks=["Unplug the washer first. If your model has a pump filter access door at the bottom front, drain the water through the pour spout into a shallow pan, then remove and clean the filter — a jammed object can stall the pump.",
           "Check the drain hose is not kinked and the standpipe is clear: GE's test is to pour a quart of water into the standpipe and confirm it drains.",
           "Restore power and run Drain + Spin, listening for the pump. A hum with a tub full of water means stop and schedule service, as GE advises.",
           "Note whether the pump makes any sound at all — silence versus hum helps the technician separate pump from power supply."],
   cost="$0 if cleaning the filter frees a stalled pump. Drain pump replacement: roughly $180–$350 fitted.",
   pro="Call a pro if E30 returns with a clean filter and clear drain — GE's checks then test the pump motor, its power supply and stalling, which need a meter.",
   desc="GE washing machine error E30: drain pump not detected, washer will not drain. Learn the safe filter and hose checks and costs.",
   diff="Moderate DIY", verified="27 Dec 2026"),
 dict(brand="GE", appliance="Washer", code="E31", slug="ge-washer-e31-error",
   meaning="Drain timeout (E31) — GE's service fault table defines E31 as a slow drain: the pump ran but water was still in the tub when the allowed drain time ran out, so the washer stopped with water left in the drum. On the newest UltraFresh models (GFW510–GFW850) fault 31 means something else — a main control board self-check failure — so check your model number first.",
   causes=["Clogged pump filter — lint, coins and small items collect there (most common)",
           "Drain hose kinked, crushed, or pushed too far into the standpipe",
           "Drain restriction in the hose or household standpipe",
           "Drain height over 96 inches (8 feet) — GE names this as a direct cause"],
   checks=["Wait a few minutes first — GE notes pauses of up to three minutes between cycle stages are normal on many models.",
           "Unplug the washer, open the pump filter access door at the bottom front, drain through the pour spout into a shallow pan, then slowly unscrew and clean the filter. Expect about a cup of water, more if the drum is full.",
           "Straighten the drain hose, make sure the washer is not sitting on it, and confirm the discharge point is no more than 8 feet above the floor.",
           "Test the house drain as GE advises: pour a quart of water into the standpipe — if it will not drain, the plumbing, not the washer, is the problem. Then run Drain + Spin."],
   cost="$0 if cleaning the filter or hose clears it. Drain pump replacement: roughly $180–$350 fitted. A blocked house drain needs a plumber, quoted separately.",
   pro="Call a pro if E31 returns with a clean filter, clear hose and a free-flowing standpipe — GE's checks then test the drain pump itself for restriction or failure.",
   desc="GE washing machine error E31: drain timeout, water left in the drum. Learn GE's pump filter and hose checks and repair costs.",
   diff="Easy DIY", verified="27 Dec 2026"),
 dict(brand="GE", appliance="Washer", code="E38", slug="ge-washer-e38-error",
   meaning="Dispenser error (E38) — GE's service fault table defines E38 as the dispenser not finding the correct reservoir: the switches are seen in the wrong pattern while the dispenser motor runs, so detergent, bleach or softener may not be dispensed at the right time.",
   causes=["Dispenser drawer not fully closed or not seated correctly",
           "Detergent or softener build-up jamming the dispenser mechanism",
           "Dispenser motor or its position switches failed",
           "Wiring fault between the dispenser and the main control"],
   checks=["Pull the dispenser drawer out, rinse it and the compartment it slides into with warm water, and push it fully home — dried detergent can stop it seating.",
           "Use only HE detergent and do not overfill the compartments; excess product builds up and jams the mechanism.",
           "Unplug the washer for a few minutes, restore power, and run a short cycle, noting whether E38 returns at the same point each time.",
           "Do not unplug the dispenser motor connectors — GE warns the locking connector will not stay reconnected unless the motor assembly is being replaced."],
   cost="$0 if cleaning and reseating the drawer clears it. Dispenser assembly or motor replacement: roughly $200–$400 fitted.",
   pro="Call a pro if E38 returns with a clean, fully seated drawer — GE's check is the dispenser test, and the motor and switches need testing before any part is replaced.",
   desc="GE washing machine error E38: dispenser error, detergent not dispensing correctly. Learn the safe drawer checks and repair costs.",
   diff="Moderate DIY", verified="27 Dec 2026"),
]

CSS = """
:root{--navy:#0a2540;--navy2:#0e3a66;--org:#ff6b1a;--org2:#ff8a3d;--ink:#182638;--mut:#5a6b82;--bg:#f3f6fb;--card:#fff;--line:#dde6f2;--lg:#a50034;--ss:#1428a0;--ok:#0b6e4f}
*{box-sizing:border-box}body{margin:0;font-family:'Inter',system-ui,-apple-system,'Segoe UI',Roboto,Arial,sans-serif;color:var(--ink);background:var(--bg);line-height:1.65}
h1,h2,h3,.disp{font-family:'Archivo','Inter',sans-serif}
a{color:var(--org)}
header.site{position:sticky;top:0;z-index:50;background:linear-gradient(90deg,var(--navy),var(--navy2));color:#fff;box-shadow:0 2px 14px rgba(10,37,64,.25)}
.hwrap{max-width:1060px;margin:0 auto;padding:10px 18px;display:flex;align-items:center;gap:18px;flex-wrap:wrap}
.logo{display:flex;align-items:center;gap:10px;text-decoration:none;color:#fff}
.logo .wm{font-family:'Archivo';font-weight:900;font-size:22px;letter-spacing:.2px;line-height:1}
.logo .wm b{color:var(--org2);font-weight:900}
.logo small{display:block;font-family:'Inter';font-weight:500;font-size:11px;color:#a9c3de;letter-spacing:.4px}
nav.main{margin-left:auto;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
nav.main a{color:#dbe7f5;text-decoration:none;font-weight:600;font-size:14px}
nav.main a:hover{color:#fff}
.social{display:flex;gap:8px}
.social a{width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;background:transparent}
.social a:hover{background:transparent;opacity:.75}
.social svg{width:20px;height:20px}
.hero{background:linear-gradient(135deg,var(--navy) 0%,var(--navy2) 60%,#155e8a 100%);color:#fff;padding:52px 18px 46px;text-align:center}
.hero h1{font-size:42px;font-weight:900;line-height:1.12;margin:0 0 12px}
.hero h1 .hl{color:var(--org2)}
.hero p{max-width:640px;margin:0 auto 22px;color:#cfe0f2;font-size:17px}
.searchbox{max-width:560px;margin:0 auto;background:#fff;border-radius:14px;padding:6px;display:flex;gap:6px;box-shadow:0 10px 30px rgba(0,0,0,.25)}
.searchbox input{flex:1;border:0;outline:0;font-size:16px;padding:10px 12px;font-family:'Inter'}
.searchbox button{background:var(--org);color:#fff;border:0;border-radius:10px;padding:10px 20px;font-weight:700;font-family:'Archivo';cursor:pointer}
.stats{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:26px}
.stat{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.18);border-radius:12px;padding:10px 18px;text-align:center}
.stat b{display:block;font-family:'Archivo';font-size:22px;font-weight:900;color:#fff}
.stat span{font-size:12px;color:#a9c3de}
main{max-width:1060px;margin:0 auto;padding:26px 18px 60px}
main.narrow{max-width:820px}
h1.ptitle{font-size:32px;line-height:1.25;margin:8px 0 12px;font-weight:800}
h2{font-size:22px;margin:30px 0 10px;font-weight:800}
.kicker{font-family:'Archivo';font-weight:800;font-size:12px;letter-spacing:1.6px;text-transform:uppercase;color:var(--org)}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px 22px;margin:14px 0;box-shadow:0 2px 10px rgba(10,37,64,.05)}
.meaning{font-size:18px;margin:0}
ul,ol{margin:8px 0 8px 20px;padding:0}li{margin:6px 0}
ol.steps{list-style:none;margin:14px 0;padding:0;counter-reset:st}
ol.steps li{counter-increment:st;position:relative;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px 14px 58px;margin:10px 0}
ol.steps li::before{content:counter(st);position:absolute;left:14px;top:12px;width:30px;height:30px;border-radius:50%;background:var(--org);color:#fff;font-family:'Archivo';font-weight:900;display:flex;align-items:center;justify-content:center;font-size:15px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:12px;margin:14px 0}
.grid a{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 12px;text-decoration:none;color:var(--ink);text-align:center;transition:.15s;box-shadow:0 2px 8px rgba(10,37,64,.04)}
.grid a:hover{transform:translateY(-3px);border-color:var(--org);box-shadow:0 8px 20px rgba(10,37,64,.12)}
.grid a .cd{display:block;font-family:'Archivo';font-weight:900;font-size:24px;color:var(--navy)}
.grid a .br{font-size:12px;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:var(--mut)}
.grid a.hide{display:none}
.brandgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px;margin:16px 0}
.brandcard{border-radius:16px;padding:22px;color:#fff;text-decoration:none;display:block;transition:.15s}
.brandcard:hover{transform:translateY(-3px)}
.brandcard h3{margin:0 0 4px;font-size:24px;font-weight:900}
.brandcard p{margin:0;color:rgba(255,255,255,.85);font-size:14px}
.b-lg{background:linear-gradient(135deg,#a50034,#d61f55)}
.b-ss{background:linear-gradient(135deg,#1428a0,#2f6fd0)}
.codehead{display:flex;gap:18px;align-items:center;flex-wrap:wrap}
.codebadge{font-family:'Archivo';font-weight:900;font-size:52px;line-height:1;color:#fff;background:linear-gradient(135deg,var(--navy),var(--navy2));border-radius:16px;padding:16px 24px;box-shadow:0 8px 22px rgba(10,37,64,.25)}
.codebadge small{display:block;font-size:12px;font-family:'Inter';font-weight:700;letter-spacing:1.5px;color:var(--org2)}
.pills{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}
.pill{font-size:12.5px;font-weight:700;border-radius:999px;padding:5px 12px;background:#eef3fa;color:var(--navy);border:1px solid var(--line)}
.pill.org{background:#fff1e8;color:#b34a00;border-color:#ffd9c2}
.pill.grn{background:#e7f6f0;color:var(--ok);border-color:#bfe8d8}
.crumb{font-size:13px;color:var(--mut)}.crumb a{color:var(--navy2);text-decoration:none;font-weight:600}
.note{background:#fff8e6;border:1px solid #ecd27a;border-radius:12px;padding:14px 18px;font-size:14px}
.verified{display:flex;gap:10px;align-items:center;background:#e7f6f0;border:1px solid #bfe8d8;border-radius:12px;padding:12px 16px;font-size:14px;color:#084c38;margin:16px 0}
.cost{font-weight:600;font-size:17px}
.fbtn{background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 18px;font-weight:700;font-family:'Archivo';cursor:pointer;font-size:14px;color:var(--navy)}
.fbtn:hover{border-color:var(--org);color:#b34a00}
.newsletter{background:linear-gradient(135deg,var(--navy),var(--navy2));color:#fff;border-radius:16px;padding:26px;margin:30px 0;text-align:center}
.newsletter h3{margin:0 0 6px;font-size:22px;font-weight:900}
.newsletter p{color:#cfe0f2;margin:0 0 16px}
.newsletter form{display:flex;gap:6px;max-width:480px;margin:0 auto;background:#fff;padding:6px;border-radius:12px}
.newsletter input{flex:1;border:1.5px solid #b9cbdf;background:#eef4fa;border-radius:9px;outline:0;padding:10px 12px;font-size:15px;font-family:'Inter';min-width:0}
.newsletter button{background:var(--org);color:#fff;border:0;border-radius:9px;padding:10px 18px;font-weight:700;font-family:'Archivo';cursor:pointer}
footer.site{background:var(--navy);color:#cfe0f2;margin-top:20px}
.fwrap{max-width:1060px;margin:0 auto;padding:34px 18px 22px;display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:24px}
footer.site h4{color:#fff;font-family:'Archivo';margin:0 0 10px;font-size:15px}
footer.site a{color:#cfe0f2;text-decoration:none;display:block;margin:5px 0;font-size:14px}
footer.site a:hover{color:#fff}
.fbot{border-top:1px solid rgba(255,255,255,.14);padding:14px 18px;text-align:center;font-size:12.5px;color:#8fa9c4;max-width:1060px;margin:0 auto}
footer.site .social a{background:transparent}
@media(max-width:640px){.hero h1{font-size:31px}.codebadge{font-size:40px}h1.ptitle{font-size:26px}}
.finder{position:relative}
.finder select,.finder input{width:100%;padding:11px 12px;border:1.5px solid #b9cbdf;background:#eef4fa;border-radius:9px;font-size:15px;font-family:'Inter';outline:0}
.sugg{position:absolute;left:0;right:0;top:calc(100% + 4px);background:#fff;border:1px solid var(--line);border-radius:10px;box-shadow:0 10px 26px rgba(10,37,64,.16);z-index:20;overflow:hidden}
.sugg a{display:flex;justify-content:space-between;gap:10px;padding:10px 14px;color:var(--ink);text-decoration:none;font-weight:600}
.sugg a:hover{background:#fff4ec}
.sugg a span{color:var(--mut);font-size:12.5px;font-weight:700;letter-spacing:.6px;text-transform:uppercase;white-space:nowrap}
.toolgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px;margin:16px 0}
.toolcard{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;text-decoration:none;color:var(--ink);display:block;transition:.15s;box-shadow:0 2px 8px rgba(10,37,64,.04)}
.toolcard:hover{transform:translateY(-3px);border-color:var(--org);box-shadow:0 8px 20px rgba(10,37,64,.12)}
.toolcard h3{margin:0 0 4px;font-size:18px}
.toolcard p{margin:0;color:var(--mut);font-size:14px}
select.fin,input.fin{width:100%;padding:11px 12px;border:1px solid var(--line);border-radius:9px;font-size:15px;background:#fff;font-family:'Inter'}
table.data{width:100%;border-collapse:collapse;margin:12px 0;font-size:14.5px}
table.data th{background:var(--navy);color:#fff;text-align:left;padding:9px 12px;font-family:'Archivo';font-size:13px;letter-spacing:.4px}
table.data td{padding:8px 12px;border-bottom:1px solid var(--line);vertical-align:top}
table.data tr:nth-child(even) td{background:#f6f9fd}
.verdict{border-radius:14px;padding:20px 22px;margin:16px 0;border:1px solid var(--line)}
.verdict h3{margin:0 0 6px;font-size:20px}
.verdict.rep{background:#e7f6f0;border-color:#bfe8d8}
.verdict.repl{background:#fdeeee;border-color:#f3c2c2}
.verdict.mid{background:#fff8e6;border-color:#ecd27a}

/* --- visual polish 2026-12-18 (DESIGN.md): pattern, accents, focus, touch targets --- */
html{scroll-behavior:smooth}
::selection{background:var(--org);color:#fff}
img{max-width:100%;height:auto}
.hero{background-image:repeating-linear-gradient(135deg,rgba(255,255,255,.045) 0 2px,transparent 2px 14px),linear-gradient(135deg,var(--navy) 0%,var(--navy2) 60%,#155e8a 100%)}
.hero h1 .hl{background:linear-gradient(transparent 82%,rgba(255,107,26,.55) 82%)}
.stat{backdrop-filter:blur(3px);transition:.15s}
.stat:hover{border-color:rgba(255,138,61,.65);transform:translateY(-2px)}
nav.main a{position:relative;padding-bottom:3px}
nav.main a::after{content:"";position:absolute;left:0;bottom:0;height:2px;width:0;background:var(--org);transition:width .18s}
nav.main a:hover::after{width:100%}
h2{display:flex;align-items:center;gap:10px}
h2::before{content:"";flex:0 0 auto;width:5px;height:1.05em;border-radius:3px;background:var(--org)}
.card{border-top:3px solid transparent;transition:border-color .15s,box-shadow .15s}
.card:hover{border-top-color:var(--org);box-shadow:0 8px 24px rgba(10,37,64,.10)}
.grid a,.toolcard{border-top:3px solid transparent}
.grid a:hover,.toolcard:hover{border-top-color:var(--org)}
ol.steps li{transition:border-color .15s,box-shadow .15s}
ol.steps li:hover{border-color:#ffc9a8;box-shadow:0 6px 18px rgba(10,37,64,.09)}
ol.steps li::before{box-shadow:0 4px 10px rgba(255,107,26,.4)}
.codebadge{border-bottom:5px solid var(--org)}
.searchbox button,.newsletter button,.fbtn{min-height:48px;box-shadow:0 6px 16px rgba(255,107,26,.35);transition:transform .15s,box-shadow .15s}
.searchbox button:hover,.newsletter button:hover,.fbtn:hover{transform:translateY(-2px);box-shadow:0 10px 22px rgba(255,107,26,.42)}
.searchbox button:active,.newsletter button:active,.fbtn:active{transform:translateY(0)}
.searchbox input,.newsletter input,.finder select,.finder input,select.fin,input.fin{min-height:48px;font-size:16px}
a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid rgba(255,107,26,.55);outline-offset:2px}
table.data tbody tr:hover td,table.data tr:hover td{background:#fff4ec}
footer.site a{transition:color .15s,transform .15s}
footer.site a:hover{transform:translateX(3px)}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important}.grid a:hover,.toolcard:hover,.brandcard:hover,.stat:hover,.searchbox button:hover,.newsletter button:hover,.fbtn:hover,footer.site a:hover{transform:none}}
"""

LOGO_SVG = """<svg width="42" height="42" viewBox="0 0 48 48" aria-hidden="true"><rect x="2" y="2" width="44" height="44" rx="11" fill="#ff6b1a"/><path d="M30.6 12.2a7.4 7.4 0 0 0-6.9 9.6L12 33.5a4.14 4.14 0 1 0 5.9 5.9l11.6-11.7a7.4 7.4 0 0 0 9.7-7l-4.9 4.9-3.3-1-1-3.3 4.6-4.9z" fill="#fff"/></svg>"""

SOC = {
 "youtube": ("https://www.youtube.com/@FixErrorGuide", "M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"),
 "pinterest": ("https://www.pinterest.com/fixerrorguide/", "M12.017 0C5.396 0 .029 5.367.029 11.987c0 5.079 3.158 9.417 7.618 11.162-.105-.949-.199-2.403.041-3.439.219-.937 1.406-5.957 1.406-5.957s-.359-.72-.359-1.781c0-1.663.967-2.911 2.168-2.911 1.024 0 1.518.769 1.518 1.688 0 1.029-.653 2.567-.992 3.992-.285 1.193.6 2.165 1.775 2.165 2.128 0 3.768-2.245 3.768-5.487 0-2.861-2.063-4.869-5.008-4.869-3.41 0-5.409 2.562-5.409 5.199 0 1.033.394 2.143.889 2.741.099.12.112.225.085.345-.09.375-.293 1.199-.334 1.363-.053.225-.172.271-.401.165-1.495-.69-2.433-2.878-2.433-4.646 0-3.776 2.748-7.252 7.92-7.252 4.158 0 7.392 2.967 7.392 6.923 0 4.135-2.607 7.462-6.233 7.462-1.214 0-2.354-.629-2.758-1.379l-.749 2.848c-.269 1.045-1.004 2.352-1.498 3.146 1.123.345 2.306.535 3.55.535 6.607 0 11.985-5.365 11.985-11.987C23.97 5.39 18.592.026 11.985.026L12.017 0z"),
 "facebook": ("https://www.facebook.com/fixerrorguide", "M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z"),
 "x": ("https://x.com/fixerrorguide", "M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z"),
}
SOC_COLORS = {"youtube": "#FF0000", "pinterest": "#E60023", "facebook": "#1877F2", "x": "#FFFFFF"}
def social_html():
    return "".join(f'<a href="{u}" target="_blank" rel="noopener" aria-label="{n}"><svg viewBox="0 0 24 24"><path fill="{SOC_COLORS[n]}" d="{p}"/></svg></a>' for n,(u,p) in SOC.items())

FAVICON = "data:image/svg+xml," + ("%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 48 48'%3E%3Crect x='2' y='2' width='44' height='44' rx='11' fill='%23ff6b1a'/%3E%3Cpath d='M30.6 12.2a7.4 7.4 0 0 0-6.9 9.6L12 33.5a4.14 4.14 0 1 0 5.9 5.9l11.6-11.7a7.4 7.4 0 0 0 9.7-7l-4.9 4.9-3.3-1-1-3.3 4.6-4.9z' fill='%23fff'/%3E%3C/svg%3E")

NEWSLETTER = """
<div class="newsletter"><h3>Get the free Error Code Cheat Sheets</h3>
<p>Three printable one-pagers: every LG and Samsung washer code, plus dryer and fridge symptom checklists — what it means and the first safe check. Plus one decoded code and one do-it-yourself fix in your inbox, every week.</p>
<form action="https://buttondown.com/api/emails/embed-subscribe/fixerrorguide" method="post" onsubmit="var b=this.querySelector('button');b.textContent='Sending…';b.disabled=true;"><input type="email" name="email" required placeholder="Your email address"><button type="submit">Send my cheat sheet</button></form>
<p style="margin:12px 0 0;font-size:13px">Free PDFs &middot; No spam &middot; Unsubscribe anytime</p>
<p style="margin:6px 0 0;font-size:13px">Rather not wait for the email? Download directly: <a href="/error-code-cheat-sheet.pdf">Complete cheat sheet (all codes)</a> &middot; <a href="/washer-error-code-cheat-sheet.pdf">Washer cheat sheet</a> &middot; <a href="/dryer-troubleshooting-cheat-sheet.pdf">Dryer cheat sheet</a> &middot; <a href="/fridge-troubleshooting-cheat-sheet.pdf">Fridge cheat sheet</a></p></div>
"""

def page(title, body, desc, hero="", canonical="", image="/images/display-home.webp"):
    og = ""
    if canonical and not canonical.endswith(("/thanks", "/confirmed", "/ask-thanks")):
        t, d = html.escape(title + " | FixErrorGuide", quote=True), html.escape(desc, quote=True)
        og = (f'<meta property="og:type" content="website">\n'
              f'<meta property="og:site_name" content="FixErrorGuide">\n'
              f'<meta property="og:title" content="{t}">\n'
              f'<meta property="og:description" content="{d}">\n'
              f'<meta property="og:url" content="{canonical}">\n'
              + (f'<meta property="og:image" content="{SITE_BASE}{image}">\n' if image else '')
              + f'<meta name="twitter:card" content="{"summary_large_image" if image else "summary"}">\n'
              f'<meta name="twitter:title" content="{t}">\n'
              f'<meta name="twitter:description" content="{d}">\n'
              + (f'<meta name="twitter:image" content="{SITE_BASE}{image}">\n' if image else ''))
        if canonical == SITE_BASE + "/":
            og += ('<script type="application/ld+json">{"@context":"https://schema.org",'
                   '"@type":"WebSite","name":"FixErrorGuide","url":"' + SITE_BASE + '/"}</script>\n')
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} | FixErrorGuide</title>
<meta name="description" content="{html.escape(desc)}">
{('<link rel="canonical" href="' + canonical + '">') if canonical else ''}
{og.rstrip()}
<meta name="google-site-verification" content="Zue3je6DCsjs6V7oQCbEP70AU7M6sKepnncszhgXf2c">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-3KF128VQSR"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-3KF128VQSR');</script>
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@700;800;900&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>{CSS}</style></head>
<body>
<header class="site"><div class="hwrap">
<a class="logo" href="/">{LOGO_SVG}<span><span class="wm">Fix<b>Error</b>Guide</span><small>APPLIANCE ERROR CODES, DECODED</small></span></a>
<nav class="main"><a href="/">Home</a><a href="/#brands">Brands</a><a href="/repair-cost-estimator">Repair Costs</a><a href="/faq">FAQ</a><a href="/about">About</a><a href="/contact">Ask a Fix</a><span class="social">{social_html()}</span></nav>
</div></header>
{hero}
<main>{body}</main>
<footer class="site"><div class="fwrap">
<div><a class="logo" href="/">{LOGO_SVG}<span><span class="wm">Fix<b>Error</b>Guide</span><small>APPLIANCE ERROR CODES, DECODED</small></span></a>
<p style="font-size:14px;margin:12px 0 0">Every code checked against the manufacturer's own documentation — what it means, what caused it, and what a fair repair costs.</p></div>
<div><h4>Popular codes</h4><a href="/lg-washer-oe-error">LG OE — drain error</a><a href="/samsung-washer-4c-error">Samsung 4C — water supply</a><a href="/lg-washer-ue-error">LG UE — unbalanced load</a><a href="/samsung-washer-5c-error">Samsung 5C — drain error</a></div>
<div><h4>Free tools</h4><a href="/repair-cost-estimator">Repair Cost Estimator</a><a href="/repair-or-replace">Repair or Replace?</a><a href="/symptom-finder">Symptom Finder</a><a href="/washer-error-code-cheat-sheet.pdf">Washer cheat sheet (PDF)</a></div>
<div><h4>Follow FixErrorGuide</h4><div class="social">{social_html()}</div><p style="font-size:13.5px">New codes and repair walk-throughs every week, on every channel.</p></div>
</div>
<div class="fbot">FixErrorGuide — Always unplug an appliance and turn off its water supply before any check. When in doubt, call a qualified technician. · <a href="/privacy" style="display:inline;margin:0;font-size:12.5px;color:#cfe0f2;text-decoration:underline">Privacy Policy</a></div>
</footer>
</body></html>"""

# Official manufacturer documentation links (each distinct URL opened and
# verified 8 Dec 2026). Group defaults by (brand, appliance); per-slug
# overrides where the manufacturer publishes a code-specific page.
OFFICIAL_SOURCES = {
    ("LG", "Washer"): ("https://www.lg.com/us/support/help-library/lg-front-load-washer-error-code-list--20155069413456",
                       "LG's official front-load washer error-code list"),
    ("Samsung", "Washer"): ("https://www.samsung.com/us/support/troubleshoot/TSG10000997/",
                            "Samsung's official washing machine information and error codes page"),
    ("LG", "Dryer"): ("https://www.lg.com/us/support/help-library/lg-dryer-error-code-list--20152310891742",
                      "LG's official dryer error-code list"),
    ("Samsung", "Dryer"): ("https://www.samsung.com/us/support/troubleshoot/TSG10001006/",
                           "Samsung's official dryer error-code page"),
    ("LG", "Dishwasher"): ("https://www.lg.com/ca_en/support/product-support/troubleshoot/help-library/cs-CT52001644-20154823516545/",
                          "LG's official dishwasher error-code guide (IE inlet / OE outlet errors)"),
    ("Samsung", "Dishwasher"): ("https://www.samsung.com/ae/support/home-appliances/information-code-for-my-samsung-dishwasher-5c5e-4c4elcle/",
                               "Samsung's official dishwasher information-code page (5C/5E drainage error)"),
    ("Whirlpool", "Dishwasher"): ("https://www.whirlpool.com/content/dam/global/documents/201901/tech-sheet-w11156990-reva.pdf",
                                 "Whirlpool's official dishwasher tech sheet W11156990A (F9E1 long drain)"),
    ("Bosch", "Dishwasher"): ("https://www.bosch-home.com/kw/en/customer-service/get-support/dishwasher-errors",
                              "Bosch's official dishwasher error-code index"),
    ("Bosch", "Washer"): ("https://www.bosch-home.com/sa/en/service/get-support/washing-machine-errors",
                          "Bosch's official washing-machine error-code index"),
    ("Samsung", "Refrigerator"): ("https://www.samsung.com/us/support/troubleshoot/TSG10007315/",
                                  "Samsung's official refrigerator error codes page"),
    ("LG", "Refrigerator"): ("https://www.lg.com/uk/support/product-support/troubleshoot/help-library/cs-CT00008362-20155433210212/",
                             "LG's official Er FF / Er rF refrigerator fan error guide"),
    ("Samsung", "Oven"): ("https://www.samsung.com/sg/support/home-appliances/check-out-the-information-codes-on-my-oven/",
                          "Samsung's official oven information codes page (C-20/C-21/C-22 sensor malfunction)"),
    ("LG", "Oven"): ("https://www.lg.com/ca_en/support/product-support/troubleshoot/help-library/cs-CT20098047-1334149158351/",
                     "LG's official F9 / F-9 range error-code guide"),
    ("GE", "Oven"): ("https://products.geappliances.com/appliance/gea-support-search-content?contentId=16238",
                     "GE Appliances' official range and wall oven fault-code list (F3)"),
    ("GE", "Washer"): ("https://products.geappliances.com/appliance/gea-support-search-content?contentId=23081",
                       "GE Appliances' official front-load washer drain troubleshooting article"),
    ("Whirlpool", "Oven"): ("https://www.whirlpool.com/content/dam/global/documents/202204/tech-sheet-w11601372-reva.pdf",
                            "Whirlpool's official oven tech sheet W11601372 (F2E1 stuck keypad)"),
    ("Frigidaire", "Oven"): ("https://owner.frigidaire.com/support-articles/article/1846385-range-error-code-f30-open-probe",
                             "Frigidaire's official F30 open-probe support article"),
    ("LG", "Air Conditioner"): ("https://www.lg.com/ph/support/product-support/troubleshoot/help-library/cs-CT52008003-20155402846378/",
                                "LG's official CH05 air-conditioner communication-error guide"),
    ("Samsung", "Air Conditioner"): ("https://downloadcenter.samsung.com/content/UM/201804/20180402101121054/FJM_WF_1WAY_LATAM_IM_EN_DB68-07602A-00_171206.pdf",
                                     "Samsung's official air-conditioner manual (E101/E121 error table)"),
    ("Daikin", "Air Conditioner"): ("https://www.daikin.co.uk/content/dam/document-library/operation-manuals/ac/split/ftx-jv/FTX25JV1B_OM_3P208145-1F_EN_Operation%20manuals_English.pdf",
                                    "Daikin's official room air-conditioner operation manual (U4 code table)"),
}
OFFICIAL_SOURCE_OVERRIDES = {
    "lg-air-conditioner-ch01-error": ("https://www.lg.com/sg/support/product-support/troubleshoot/help-library/cs-CT40007351-20155399553192/",
                                      "LG's official CH01 sensor error-code guide"),
    "lg-air-conditioner-ch32-error": ("https://www.lg.com/ph/support/product-support/troubleshoot/help-library/cs-CT52008003-20155402846378/",
                                      "LG's official CH32 low-refrigerant error-code guide"),
    "samsung-air-conditioner-e154-error": ("https://www.samsung.com/in/support/home-appliances/what-to-do-in-case-of-e154-error-in-samsung-air-conditioners/",
                                           "Samsung's official E154 indoor fan error page"),
    "samsung-air-conditioner-e554-error": ("https://downloadcenter.samsung.com/content/UM/201804/20180402101121054/FJM_WF_1WAY_LATAM_IM_EN_DB68-07602A-00_171206.pdf",
                                           "Samsung's official air-conditioner manual (E554 refrigerant leakage table)"),
    "daikin-air-conditioner-u0-error": ("https://www.daikin.co.uk/content/dam/document-library/operation-manuals/ac/split/ftx-jv/FTX25JV1B_OM_3P208145-1F_EN_Operation%20manuals_English.pdf",
                                        "Daikin's official room air-conditioner operation manual (U0 refrigerant shortage table)"),
    "whirlpool-washer-f21-error": ("https://producthelp.whirlpool.com/Laundry/Washers/Product_Info/Washer_Product_Assistance/What_is_an_F21_or_F02_Error_Code_on_a_Front_Load_Washer",
                                   "Whirlpool's official F21/F02 front-load washer page"),
    "whirlpool-washer-f20-error": ("https://producthelp.whirlpool.com/Laundry/Washers/Product_Info/Washer_Product_Assistance/What_is_an_F20_or_FH_Error_Code_on_a_Front_Load_Washer",
                                   "Whirlpool's official F20/FH front-load washer page"),
    "whirlpool-washer-f22-error": ("https://producthelp.whirlpool.com/Laundry/Washers/Front_Load_Washers/Error_Codes/%22F%22_Error_Codes/F22_-_Front_Load_Washer",
                                   "Whirlpool's official F22 front door lock page"),
    "whirlpool-washer-fdl-error": ("https://producthelp.whirlpool.com/Laundry/Washers/Front_Load_Washers/Error_Codes/%22F%22_Error_Codes/F22_-_Front_Load_Washer",
                                   "Whirlpool's official F22 front door lock page (F/dL is the older display form)"),
    "whirlpool-dryer-f01-error": ("https://producthelp.whirlpool.com/Laundry/Dryers/Dryer/Error_Codes/Starts_with_F/F01_-_Error_Code_-_Dryer",
                                  "Whirlpool's official F01 dryer error-code page"),
    "whirlpool-dryer-pf-error": ("https://www.whirlpool.com/content/dam/global/documents/202202/owners-manual-w11555811-revC.pdf",
                                  "Whirlpool's official dryer owner's manual (PF power-failure code)"),
    "lg-dishwasher-ae-error": ("https://www.lg.com/us/support/help-library/ae-e1-error-code-dish-washer-CT10000009-20150140935066",
                               "LG's official AE & E1 dishwasher error-code guide"),
    "lg-dishwasher-fe-error": ("https://www.lg.com/us/support/help-library/lg-dishwasher-guide-to-error-codes--20154823515108",
                               "LG's official dishwasher guide to error codes (FE/AE(RE) excess water)"),
    "samsung-dishwasher-4c-error": ("https://www.samsung.com/uk/support/home-appliances/5c-5e-4c-4e-and-lc-le-information-codes-on-my-dishwasher/",
                                    "Samsung's official dishwasher information-code page (4C/4E water supply)"),
    "whirlpool-dishwasher-f8e3-error": ("https://whirlpool.com.au/cdn/shop/files/Whirlpool_WDFS3R4NWEAU_User-Manual.pdf?v=7239164571404507240",
                                        "Whirlpool's official dishwasher user manual (F8 E3 cycle ends prematurely)"),
    "samsung-dishwasher-lc-error": ("https://www.samsung.com/us/support/troubleshoot/TSG10004499/",
                                    "Samsung's official dishwasher error-code page (LC/LE leakage error)"),
    "bosch-washer-e18-error": ("https://www.bosch-home.com/us/owner-support/get-support/e18-in-display",
                               "Bosch's official E18 washing-machine error-code page"),
    "bosch-washer-e17-error": ("https://www.bosch-home.com/sa/en/service/get-support/error-e17-or-f17-washing-machine",
                               "Bosch's official E17/F17 washing-machine error page"),
    "bosch-washer-e16-error": ("https://www.bosch-home.com/sa/en/service/get-support/error-e16-or-f16-washing-machine",
                               "Bosch's official E16/F16 washing-machine error page"),
    "bosch-washer-e23-error": ("https://www.bosch-home.com/sa/en/service/get-support/error-e23-or-f23-washing-machine",
                               "Bosch's official E23/F23 AquaStop error page"),
    "bosch-washer-e19-error": ("https://www.bosch-home.com/sa/en/service/get-support/error-e19-or-f19-washing-machine",
                               "Bosch's official E19/F19 washing-machine error page"),
    "lg-air-conditioner-ch07-error": ("https://www.lg.com/ca_en/support/product-support/troubleshoot/help-library/cs-CT32013622-20153141980769/",
                                      "LG's official CH07 different-operation-mode guide"),
    "lg-refrigerator-er-if-error": ("https://www.lg.com/ca_en/support/product-support/troubleshoot/help-library/cs-CT20098040-20152950898035/",
                                    "LG's official IF / F1 ice maker fan error guide"),
    "lg-refrigerator-er-cf-error": ("https://www.lg.com/us/support/help-library/lg-refrigerator-troubleshooting-an-e-cf-error-code--20153150977226",
                                    "LG's official E CF condenser fan error guide"),
    "samsung-oven-c-d0-error": ("https://www.samsung.com/pk/support/home-appliances/check-out-the-information-codes-on-my-oven/",
                                   "Samsung's official oven information codes page (C-d0 button problem)"),
    "samsung-oven-c-f0-error": ("https://www.samsung.com/pk/support/home-appliances/check-out-the-information-codes-on-my-oven/",
                                   "Samsung's official oven information codes page (C-F0 board communication)"),
    "ge-oven-f2-error": ("https://products.geappliances.com/appliance/gea-support-search-content?contentId=16238",
                                   "GE Appliances' official range and wall oven fault-code list (F2/F20)"),
    "whirlpool-oven-f3e0-error": ("https://www.whirlpool.com/content/dam/global/documents/202204/tech-sheet-w11601372-reva.pdf",
                                   "Whirlpool's official oven tech sheet W11601372 (F3E0 sensor open or shorted)"),
    "frigidaire-oven-f10-error": ("https://owner.frigidaire.com/support-articles/article/1846380-ranges-error-code-guide",
                                   "Frigidaire's official range error code guide (F10 thermal runaway)"),
    "lg-refrigerator-er-co-error": ("https://www.lg.com/uk/support/product-support/troubleshoot/help-library/cs-CT00008362-20154835862441/",
                                    "LG's official refrigerator digital error-code list (CO communication error)"),
    "samsung-dryer-de-error": ("https://www.samsung.com/africa_en/support/home-appliances/check-the-information-codes-of-the-dryer/",
                               "Samsung's official dryer information codes page (dC/dE door is open)"),
    "whirlpool-dryer-af-error": ("https://www.whirlpool.com/content/dam/global/documents/200905/owners-manual-W10260038-RevA.pdf",
                                 "Whirlpool's official dryer Use & Care Guide W10260038A (AF low airflow condition)"),
}
def official_source(c):
    if c["slug"] in OFFICIAL_SOURCE_OVERRIDES:
        return OFFICIAL_SOURCE_OVERRIDES[c["slug"]]
    url, label = OFFICIAL_SOURCES[(c["brand"], c["appliance"])]
    if c["brand"] == "Bosch":
        _noun = "dishwasher" if c["appliance"] == "Dishwasher" else "washing-machine"
        label = f"Bosch's official {_noun} error-code index (includes {c['code']})"
    return url, label

def last_updated(c):
    """Real, documented last-update date for a code page — never the build date.

    Basis (project records): the 8 Dec 2026 priority batch updated every one
    of the 40 code pages then on the site (upload-staging-fix-priority
    MANIFEST.txt lists all 40), adding the manufacturer official-source link
    above — each distinct URL opened and verified that day — and the page
    illustration; the oven and refrigerator batches were themselves verified
    8 Dec 2026, and the air-conditioner batch was verified 10 Dec 2026
    (logs/supervisor-2026-12-08.md, logs/supervisor-2026-12-10.md, and the
    per-code `verified` field; the first 15 washer pages default to the
    26 Nov 2026 launch verification). So the last update is the later of the
    page's own verification date and 8 Dec 2026. When a page is genuinely
    reviewed again, set an explicit `updated` field on its code dict.
    """
    from datetime import datetime
    if c.get("updated"):
        return c["updated"]
    verified = c.get("verified", "26 Nov 2026")
    floor = "8 Dec 2026"
    fmt = "%d %b %Y"
    return verified if datetime.strptime(verified, fmt) > datetime.strptime(floor, fmt) else floor

BRAND_ACCENT = {"LG": "#a50034", "Samsung": "#1428a0", "Whirlpool": "#155e8a",
                "Bosch": "#5a6b82", "GE": "#0b6e4f", "Frigidaire": "#b34a00", "Daikin": "#009edb"}
def code_illustration(c):
    """Original inline SVG: appliance outline with the code on its display.
    Generated per code page so every guide carries an illustration without
    extra image files or manufacturer artwork."""
    code = html.escape(c["code"])
    accent = BRAND_ACCENT.get(c["brand"], "#0e3a66")
    fs = 30 if len(c["code"]) <= 3 else (25 if len(c["code"]) == 4 else 21)
    display = (f'<rect x="262" y="52" width="116" height="42" rx="7" fill="#0a2540"/>'
               f'<text x="320" y="{52 + 42 // 2 + fs // 3}" text-anchor="middle" '
               f'font-family="\'Courier New\',monospace" font-weight="bold" font-size="{fs}" fill="#ff6b1a">{code}</text>')
    knob = ('<circle cx="222" cy="73" r="16" fill="#eef3fa" stroke="#5a6b82" stroke-width="2"/>'
            '<line x1="222" y1="73" x2="222" y2="61" stroke="#5a6b82" stroke-width="3"/>'
            '<circle cx="404" cy="64" r="5" fill="#dde6f2"/><circle cx="424" cy="64" r="5" fill="#dde6f2"/>'
            f'<rect x="396" y="80" width="42" height="5" rx="2.5" fill="{accent}"/>')
    app = c["appliance"]
    if app in ("Washer", "Dryer"):
        body_svg = (f'<rect x="190" y="30" width="260" height="300" rx="16" fill="#ffffff" stroke="#dde6f2" stroke-width="2"/>'
                    f'<line x1="190" y1="112" x2="450" y2="112" stroke="#dde6f2" stroke-width="2"/>{knob}{display}'
                    '<circle cx="320" cy="222" r="76" fill="#182638"/>'
                    '<circle cx="320" cy="222" r="76" fill="none" stroke="#5a6b82" stroke-width="9"/>'
                    '<circle cx="320" cy="222" r="52" fill="#0e3a66"/>'
                    '<path d="M286 196a42 42 0 0 1 27-14" fill="none" stroke="#7fb2e0" stroke-width="7" stroke-linecap="round" opacity="0.7"/>')
    elif app == "Dishwasher":
        body_svg = (f'<rect x="205" y="30" width="230" height="300" rx="14" fill="#ffffff" stroke="#dde6f2" stroke-width="2"/>'
                    f'<line x1="205" y1="112" x2="435" y2="112" stroke="#dde6f2" stroke-width="2"/>{display}'
                    f'<rect x="240" y="128" width="160" height="10" rx="5" fill="{accent}"/>'
                    '<line x1="235" y1="185" x2="405" y2="185" stroke="#dde6f2" stroke-width="3"/>'
                    '<line x1="235" y1="225" x2="405" y2="225" stroke="#dde6f2" stroke-width="3"/>'
                    '<line x1="235" y1="265" x2="405" y2="265" stroke="#dde6f2" stroke-width="3"/>'
                    '<circle cx="320" cy="205" r="7" fill="#eef3fa" stroke="#5a6b82" stroke-width="2"/>')
    elif app == "Refrigerator":
        body_svg = (f'<rect x="235" y="22" width="170" height="316" rx="14" fill="#ffffff" stroke="#dde6f2" stroke-width="2"/>'
                    '<line x1="320" y1="22" x2="320" y2="205" stroke="#dde6f2" stroke-width="2"/>'
                    '<line x1="235" y1="205" x2="405" y2="205" stroke="#dde6f2" stroke-width="2"/>'
                    f'{display}'
                    '<rect x="300" y="120" width="7" height="58" rx="3.5" fill="#5a6b82"/>'
                    '<rect x="333" y="120" width="7" height="58" rx="3.5" fill="#5a6b82"/>'
                    '<rect x="300" y="222" width="40" height="7" rx="3.5" fill="#5a6b82"/>')
    elif app == "Air Conditioner":
        body_svg = (f'<rect x="150" y="40" width="340" height="120" rx="18" fill="#ffffff" stroke="#dde6f2" stroke-width="2"/>'
                    f'<rect x="150" y="132" width="340" height="12" rx="6" fill="{accent}"/>'
                    '<line x1="175" y1="72" x2="245" y2="72" stroke="#dde6f2" stroke-width="3"/>'
                    '<line x1="175" y1="90" x2="245" y2="90" stroke="#dde6f2" stroke-width="3"/>'
                    f'{display}'
                    '<path d="M210 185 q14 22 0 44 q-14 22 0 44" fill="none" stroke="#7fb2e0" stroke-width="6" stroke-linecap="round" opacity="0.8"/>'
                    '<path d="M320 185 q14 22 0 44 q-14 22 0 44" fill="none" stroke="#7fb2e0" stroke-width="6" stroke-linecap="round" opacity="0.8"/>'
                    '<path d="M430 185 q14 22 0 44 q-14 22 0 44" fill="none" stroke="#7fb2e0" stroke-width="6" stroke-linecap="round" opacity="0.8"/>')
    else:  # Oven / range
        body_svg = (f'<rect x="185" y="30" width="270" height="300" rx="14" fill="#ffffff" stroke="#dde6f2" stroke-width="2"/>'
                    f'<line x1="185" y1="112" x2="455" y2="112" stroke="#dde6f2" stroke-width="2"/>{knob}{display}'
                    f'<rect x="215" y="126" width="210" height="10" rx="5" fill="{accent}"/>'
                    '<rect x="215" y="152" width="210" height="140" rx="10" fill="#182638"/>'
                    '<rect x="232" y="168" width="176" height="108" rx="8" fill="#0e3a66"/>'
                    '<line x1="232" y1="200" x2="408" y2="200" stroke="#7fb2e0" stroke-width="3" opacity="0.6"/>'
                    '<line x1="232" y1="232" x2="408" y2="232" stroke="#7fb2e0" stroke-width="3" opacity="0.6"/>')
    _art = "an" if c["brand"] == "LG" else "a"
    alt = (f"Illustration of {_art} {c['brand']} {app.lower()} control panel display "
           f"showing error code {c['code']}")
    caption = (f"Illustration: {_art} {c['brand']} {app.lower()} display showing {c['code']}. "
               "Original FixErrorGuide illustration — your model's panel layout may differ.")
    return (f'<figure style="margin:18px 0;text-align:center">'
            f'<svg viewBox="0 0 640 360" width="640" height="360" role="img" '
            f'aria-label="{html.escape(alt, quote=True)}" '
            f'style="max-width:100%;height:auto;background:#f3f6fb;border:1px solid var(--line);border-radius:14px">'
            f'<title>{html.escape(alt)}</title>{body_svg}</svg>'
            f'<figcaption style="font-size:13px;color:var(--mut);margin-top:6px">{html.escape(caption)}</figcaption></figure>')

# Illustrative photos per appliance category (AI-generated for FixErrorGuide,
# 2026-12-14; generic appliances, no manufacturer artwork or logos).
# Three scenes per category, rotated by slug so pages do not all look alike.
CODE_IMAGE_SCENES = {
    "Washer": ["front-load washing machine control panel and round door in a bright laundry room",
               "laundry being loaded into an open front-load washing machine",
               "technician checking the drain filter at the bottom front of a washing machine"],
    "Dryer": ["front-load tumble dryer with a round door in a laundry room",
              "lint filter being pulled from a clothes dryer",
              "folded warm towels beside an open clothes dryer"],
    "Dishwasher": ["open dishwasher with racks of clean plates in a modern kitchen",
                   "dishwasher control panel buttons and door handle",
                   "dishwasher filter being cleaned at the bottom of the tub"],
    "Refrigerator": ["stainless French-door refrigerator in a bright kitchen",
                     "open refrigerator shelves with food and light frost on the back panel",
                     "refrigerator door water and ice dispenser"],
    "Oven": ["stainless electric range with glass cooktop and oven window",
             "oven control knobs and digital temperature display",
             "open oven with a glowing heating element and empty racks"],
    "Air Conditioner": ["wall-mounted split air conditioner indoor unit in a living room",
                        "outdoor air conditioner condenser unit beside a house wall",
                        "remote control pointed at a wall-mounted air conditioner"],
}
_CODE_PHOTO_COUNTER = {}
def code_photo(c):
    """Each appliance's own picture with this page's code on its display."""
    src = f"/images/display-{c['slug']}.webp"
    alt = (f"{c['brand']} {c['appliance'].lower()} display showing error code {c['code']}")
    caption = (f"Illustrative display for the {c['brand']} {c['appliance'].lower()}: "
               f"error code {c['code']} as it appears on the control panel. "
               "Your model's panel layout may differ.")
    return src, alt, caption

DIFF = {"OE":"Easy DIY","UE":"Easy DIY","IE":"Easy DIY","CL":"Easy DIY","4C":"Easy DIY","5C":"Easy DIY","SUD":"Easy DIY","F21":"Easy DIY","F20":"Easy DIY",
        "dE":"Moderate DIY","dC":"Moderate DIY","FE":"Moderate DIY","LC":"Moderate DIY","F/dL":"Moderate DIY","F22":"Moderate DIY",
        "LE":"Pro recommended","PE":"Pro recommended","tE":"Pro recommended","1E":"Pro recommended",
        "D80":"Easy DIY","D90":"Easy DIY","F01":"Pro recommended",
        "E15":"Pro recommended","E24":"Easy DIY","E25":"Moderate DIY","AE":"Moderate DIY","E22":"Easy DIY","F9E1":"Easy DIY",
        "22E":"Moderate DIY","21E":"Moderate DIY","OF OF":"Easy DIY","Er FF":"Moderate DIY","Er rF":"Moderate DIY",
        "40E":"Pro recommended","39E":"Pro recommended","Er IF":"Moderate DIY","Er CF":"Pro recommended","Er CO":"Pro recommended"}

urls = ["index.html"]
# code pages
for c in CODES:
    lis = "".join(f"<li>{html.escape(x)}</li>" for x in c["causes"])
    ols = "".join(f"<li>{html.escape(x)}</li>" for x in c["checks"])
    _rel_items = [i for i in CODES if i["brand"] == c["brand"] and i["appliance"] == c["appliance"] and i["slug"] != c["slug"]]
    if len(_rel_items) < 3:  # singleton hubs: cross-link same-appliance codes of other brands
        _rel_items += [i for i in CODES if i["appliance"] == c["appliance"] and i["brand"] != c["brand"]][:4 - len(_rel_items)]
    rel = "".join(f'<a href="/{i["slug"]}"><span class="br">{i["brand"]} {i["appliance"]}</span><span class="cd">{i["code"]}</span></a>'
                  for i in _rel_items)
    _diff = c.get("diff", DIFF.get(c["code"], "Moderate DIY"))
    _src_url, _src_label = official_source(c)
    _updated = last_updated(c)
    FAQ_QA = [
        (f"What does {c['brand']} {c['appliance'].lower()} error code {c['code']} mean?", c["meaning"]),
        (f"What causes the {c['brand']} {c['code']} error code?",
         "The most likely causes are: " + "; ".join(x.rstrip(".") for x in c["causes"]) + "."),
        (f"Can I fix {c['brand']} error code {c['code']} myself, and what does a repair cost?",
         f"Difficulty: {_diff}. Start with the safe checks in this guide; if the code returns, a technician is recommended. {c['cost']}"),
    ]
    code_schema = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ_QA]},
        ensure_ascii=False) + "</script>"
    faq_html = "<h2>Frequently asked questions</h2>" + "".join(
        f"<h3>{html.escape(q)}</h3><p>{html.escape(a)}</p>" for q, a in FAQ_QA)
    SAFETY_NOTES = {"Dryer": ("unplug the dryer before opening any panel. On a gas dryer, also close the gas supply valve. "
                               "Electric dryers run on 240 volts — never work inside one while it is plugged in."),
                    "Dishwasher": "unplug the dishwasher and close its water supply valve before opening any panel or filter.",
                    "Refrigerator": "unplug the refrigerator before opening any panel, and move perishable food to a cooler before a manual defrost.",
                    "Oven": ("turn the oven off and let it cool completely before any check, and switch off its breaker before any inspection. "
                             "On a gas range, if you smell gas, do not touch electrical switches or try to light anything — leave the area and contact your gas supplier or fire department from outside."),
                    "Air Conditioner": ("switch the air conditioner off at its breaker before any check, and never open the indoor or outdoor unit "
                                        "or touch the wiring between them — it carries mains power, and refrigerant work needs a licensed technician.")}
    SAFETY_NOTE = SAFETY_NOTES.get(c["appliance"], "unplug the washer and close its water taps before opening any panel or filter.")
    _photo_src, _photo_alt, _photo_caption = code_photo(c)
    img_html = (f'<figure style="margin:18px 0"><img src="{_photo_src}" alt="{html.escape(_photo_alt, quote=True)}" '
                f'width="1200" height="675" loading="lazy" '
                f'style="max-width:100%;height:auto;border-radius:14px;border:1px solid var(--line)">'
                f'<figcaption style="font-size:13px;color:var(--mut);margin-top:6px">{html.escape(_photo_caption)}</figcaption></figure>')
    if c.get("img"):
        _im = c["img"]
        img_html += (f'<figure style="margin:18px 0"><img src="{_im["src"]}" alt="{html.escape(_im["alt"], quote=True)}" '
                    f'width="{_im["w"]}" height="{_im["h"]}" loading="lazy" style="max-width:100%;height:auto">'
                    f'<figcaption style="font-size:13px;color:var(--mut);margin-top:6px">{html.escape(_im["caption"])}</figcaption></figure>')
    body = f"""
<p class="crumb"><a href="/">Home</a> › <a href="/{c['brand'].lower()}-{c['appliance'].lower().replace(' ', '-')}-error-codes">{c['brand']} {c['appliance']} error codes</a> › {c['code']}</p>
<div class="codehead"><div class="codebadge"><small>{c['brand']} {c['appliance']}</small>{c['code']}</div>
<div><h1 class="ptitle" style="margin:0">{c['brand']} {c['appliance']} Error Code {c['code']}</h1>
<div class="pills"><span class="pill org">{_diff}</span><span class="pill grn">Checked against {c['brand']} documentation</span><span class="pill">Updated Dec 2026</span></div></div></div>
<div class="card"><p class="kicker">What it means</p><p class="meaning">{html.escape(c['meaning'])}</p></div>
{img_html}
<h2>Most likely causes</h2><ul>{lis}</ul>
<h2>Safe checks you can do yourself</h2><ol class="steps">{ols}</ol>
<h2>What a repair usually costs</h2><div class="card"><p class="cost">{html.escape(c['cost'])}</p></div>
<h2>When to call a professional</h2><p>{html.escape(c['pro'])}</p>
<div class="verified"><span>✔</span><span><strong>Verified source:</strong> this guide was checked against {c['brand']}'s official documentation for this code, and cross-checked with technician references, on {c.get("verified", "26 Nov 2026")}. <a href="{html.escape(_src_url, quote=True)}" target="_blank" rel="noopener">Official source: {html.escape(_src_label)} ↗</a><br><strong>Last updated:</strong> {_updated}.</span></div>
<div class="note">Safety first: {SAFETY_NOTE} Codes can vary slightly between models — your user manual is the final reference for your exact machine.</div>
{faq_html}
<h2>More {c['appliance'].lower()} error codes</h2><div class="grid">{rel}</div>
<div class="card" style="border-color:var(--org);background:#fff8f2"><p class="kicker">Still stuck?</p>
<p style="margin:4px 0 10px"><strong>Ask a Fix:</strong> tell us your brand, model and the code you are seeing — unlisted codes go to the top of our research list and the answer becomes a published guide.</p>
<a href="/contact" style="display:inline-block;background:var(--org);color:#fff;text-decoration:none;font-weight:700;font-family:'Archivo';padding:11px 20px;border-radius:10px">Ask about my code →</a>
<p style="margin:10px 0 0;font-size:13px;color:var(--mut)">Every answer is checked against the manufacturer's documentation before it is published.</p>
<p style="margin:8px 0 0;font-size:13px;color:var(--mut)">Spotted a mistake, or a code we do not cover? <a href="/contact?type=report&brand={c['brand']}&code={html.escape(c['code'], quote=True)}">Report a missing or incorrect code</a></p></div>
<div class="card" id="feedback"><p class="kicker">Was this guide useful?</p>
<p style="margin:4px 0 12px"><strong>Did this fix your problem?</strong></p>
<form action="https://formsubmit.co/fixerrorguide@gmail.com" method="POST" style="display:flex;gap:8px;flex-wrap:wrap">
<input type="hidden" name="_subject" value="Fix feedback: {c['brand']} {c['code']}">
<input type="hidden" name="_template" value="table">
<input type="hidden" name="_captcha" value="false">
<input type="hidden" name="_next" value="https://fixerrorguide.com/{c['slug']}#feedback">
<button class="fbtn" type="submit" name="fixed" value="Yes">Yes, it helped</button>
<button class="fbtn" type="submit" name="fixed" value="No">No, still broken</button>
</form>
<p style="margin:10px 0 0;font-size:13px;color:var(--mut)">Your answer helps us decide which codes to improve next — no email needed.</p></div>
{code_schema}
{NEWSLETTER}
"""
    fn = c["slug"] + ".html"
    if c.get("desc"):
        meta_desc = c["desc"]
    else:
        # Short auto description (<160 chars): brand + appliance + code + as
        # much of the meaning's first sentence as fits, cut only at a clause
        # boundary so the promise stays complete, not cut mid-thought.
        import re as _re
        _m = _re.sub(r"\s*\([^)]*\)", "", c["meaning"]).split(". ")[0].rstrip(".")
        _prefix = f"{c['brand']} {c['appliance'].lower()} error {c['code']}: "
        _suffix = ". Causes, safe checks and repair costs."
        meta_desc = _prefix + _m[0].lower() + _m[1:] + _suffix
        if len(meta_desc) >= 160:
            _clause = _m.split(" — ")[0].rstrip(" ,;:")
            meta_desc = _prefix + _clause[0].lower() + _clause[1:] + _suffix
        if len(meta_desc) >= 160:
            _budget = 159 - len(_prefix) - len(_suffix)
            _cut = _m[:_budget].rsplit(" ", 1)[0].rstrip(" ,;:")
            meta_desc = _prefix + _cut[0].lower() + _cut[1:] + _suffix
    with open(os.path.join(OUT, fn), "w") as f:
        f.write(page(f"{c['brand']} {c['appliance']} {c['code']} Error", body,
                     meta_desc, canonical=f"{SITE_BASE}/{c['slug']}", image=_photo_src))
    urls.append(fn)

# brand hubs + index
brands = {}
for c in CODES:
    brands.setdefault(c["brand"], []).append(c)
hub_groups = {}
for c in CODES:
    hub_groups.setdefault((c["brand"], c["appliance"]), []).append(c)
APPLIANCE_NOUN = {"Washer": ("washing machines", "washing machine"), "Dryer": ("dryers", "dryer"),
                  "Dishwasher": ("dishwashers", "dishwasher"), "Refrigerator": ("refrigerators", "refrigerator"),
                  "Oven": ("ovens and ranges", "oven"), "Air Conditioner": ("air conditioners", "air conditioner")}
hub_links = ""
for (b, a), items in hub_groups.items():
    plural, singular = APPLIANCE_NOUN.get(a, (a.lower() + "s", a.lower()))
    cards = "".join(f'<a href="/{i["slug"]}"><span class="br">{b} {a}</span><span class="cd">{i["code"]}</span></a>' for i in items)
    HUB_QA = [
        (f"Where is the error code shown on a {b} {singular}?",
         f"The code appears on the digital display on the control panel. Write it down exactly as shown — including any letters — before you switch the machine off, so you can look up the right guide."),
        (f"Are {b} {singular} error codes the same on every model?",
         f"Most {b} codes mean the same thing across models, but a few vary slightly by model and year. Every guide here is checked against {b}'s own documentation, and your user manual is the final reference for your exact machine."),
        (f"What should I do first when my {b} {singular} shows an error code?",
         ("Note the code, then turn the oven off and let it cool. Open the code's guide above for the safe checks you can do yourself, and check what a fair repair costs before you call anyone."
          if a == "Oven" else
          "Note the code, then switch the machine off and unplug it. Open the code's guide above for the safe checks you can do yourself — many codes clear with a filter clean, a hose check or a simple reset — and check what a fair repair costs before you call anyone.")),
    ]
    hub_schema = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in HUB_QA]},
        ensure_ascii=False) + "</script>"
    hub_faq_html = "<h2>Frequently asked questions</h2>" + "".join(
        f"<h3>{html.escape(q)}</h3><p>{html.escape(a)}</p>" for q, a in HUB_QA)
    hub = f'<p class="crumb"><a href="/">Home</a> › {b}</p><p class="kicker">{b} {plural}</p><h1 class="ptitle">{b} {a} Error Codes</h1><p>Every {b} {singular} error code we cover, with its meaning, the most likely causes, safe checks and typical repair costs — each one checked against {b}\'s own documentation.</p><div class="grid">{cards}</div>{hub_faq_html}{hub_schema}{NEWSLETTER}'
    fn = b.lower() + "-" + a.lower().replace(" ", "-") + "-error-codes.html"
    with open(os.path.join(OUT, fn), "w") as f:
        f.write(page(f"{b} {a} Error Codes", hub, f"Complete list of {b} {singular} error codes with meanings, causes and fixes.", canonical=f"{SITE_BASE}/{fn[:-5]}",
                     image=f"/images/display-hub-{b.lower()}-{a.lower().replace(' ', '-')}.webp"))
    urls.append(fn)
    cls = "b-lg" if b == "LG" else "b-ss"
    _grad = {"Whirlpool": "linear-gradient(135deg,#0e3a66,#155e8a)",
             "Bosch": "linear-gradient(135deg,#5a6b82,#182638)",
             "GE": "linear-gradient(135deg,#0b6e4f,#155e8a)",
             "Frigidaire": "linear-gradient(135deg,#7a3b00,#ff6b1a)",
             "Daikin": "linear-gradient(135deg,#0e3a66,#009edb)"}.get(b)
    _style = f' style="background:{_grad}"' if _grad else ""
    hub_links += f'<a class="brandcard {cls}"{_style} href="/{fn[:-5]}"><h3>{b} {a}</h3><p>{len(items)} {a.lower()} error codes decoded →</p></a>'

allcards = "".join(f'<a data-q="{i["brand"]} {i["code"]} {i["appliance"]}" href="/{i["slug"]}"><span class="br">{i["brand"]} {i["appliance"]}</span><span class="cd">{i["code"]}</span></a>' for i in CODES)
hero = f"""
<style>.searchwrap{{position:relative;max-width:560px;margin:0 auto;text-align:left}}.sugg a.act{{background:#fff4ec}}.sugg .none{{padding:12px 14px;color:var(--mut);font-weight:600}}</style>
<div class="hero"><h1>Your appliance is talking.<br><span class="hl">We decode it.</span></h1>
<p>Type the code on your display — get what it means, what most likely caused it, what you can safely fix yourself, and what a fair repair costs.</p>
<div class="searchwrap"><div class="searchbox"><input id="q" type="text" placeholder="Try: LG OE, Samsung 4C, UE…" autocomplete="off" role="combobox" aria-expanded="false" aria-controls="qsugg"><button id="qgo" type="button">Find my code</button></div><div class="sugg" id="qsugg" role="listbox" style="display:none"></div></div>
<div class="stats"><div class="stat"><b>{len(CODES)}+</b><span>codes decoded</span></div><div class="stat"><b>{len(brands)}</b><span>brands covered</span></div><div class="stat"><b>100%</b><span>checked vs manuals</span></div><div class="stat"><b>$0</b><span>cost to use</span></div></div>
<img src="/images/display-home.webp" alt="Appliance display showing error codes OE, 4C, E15, F21, UE and dE — FixErrorGuide decodes them" width="1200" height="675" style="max-width:100%;height:auto;border-radius:14px;margin-top:26px;box-shadow:0 10px 30px rgba(0,0,0,.25)"></div>
<script>
var QD=__HERO_DATA__;
var qin=document.getElementById('q'),qbox=document.getElementById('qsugg'),qsel=0;
function qnorm(s){{return s.toUpperCase().replace(/[^A-Z0-9]/g,'');}}
function qmatches(){{var words=qin.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
return QD.filter(function(x){{var hay=(x.b+' '+x.c+' '+x.a).toLowerCase();
return words.every(function(w){{return hay.split(' ').some(function(t){{return t.indexOf(w)===0;}})||qnorm(x.c).indexOf(qnorm(w))===0;}});}}).slice(0,8);}}
function qshow(){{var m=qmatches();
document.querySelectorAll('#codes a').forEach(function(a){{var v=qin.value.toLowerCase().trim();a.classList.toggle('hide',v!==''&&a.dataset.q.toLowerCase().indexOf(v)===-1);}});
if(!qin.value.trim()){{qbox.style.display='none';qin.setAttribute('aria-expanded','false');return;}}
if(!m.length){{qbox.innerHTML='<div class="none">No matching code yet — try a brand and code, like LG OE or Samsung 4C</div>';}}
else{{if(qsel>=m.length)qsel=0;qbox.innerHTML=m.map(function(x,i){{return '<a href="/'+x.s+'"'+(i===qsel?' class="act"':'')+'>'+x.b+' '+x.c+'<span>'+x.a+'</span></a>';}}).join('');}}
qbox.style.display='block';qin.setAttribute('aria-expanded','true');}}
qin.addEventListener('input',function(){{qsel=0;qshow();}});
qin.addEventListener('focus',qshow);
qin.addEventListener('keydown',function(e){{var m=qmatches();
if(e.key==='ArrowDown'){{e.preventDefault();qsel=Math.min(qsel+1,m.length-1);qshow();}}
else if(e.key==='ArrowUp'){{e.preventDefault();qsel=Math.max(qsel-1,0);qshow();}}
else if(e.key==='Enter'){{e.preventDefault();if(m.length)location.href='/'+m[qsel].s;}}
else if(e.key==='Escape'){{qbox.style.display='none';qin.setAttribute('aria-expanded','false');}}}});
document.getElementById('qgo').addEventListener('click',function(){{var m=qmatches();if(m.length&&qin.value.trim())location.href='/'+m[0].s;else document.getElementById('codes').scrollIntoView({{behavior:'smooth'}});}});
document.addEventListener('click',function(e){{if(e.target!==qin&&!qbox.contains(e.target)){{qbox.style.display='none';qin.setAttribute('aria-expanded','false');}}}});
</script>
"""
FINDER_DATA = json.dumps([{"b": i["brand"], "c": i["code"], "a": i["appliance"], "s": i["slug"]} for i in CODES])
hero = hero.replace("__HERO_DATA__", FINDER_DATA)
FINDER_BRANDS = "".join(f'<option value="{b}">{b}</option>' for b in sorted(brands))
FINDER = """
<div class="card" style="border-color:var(--org);background:#fff8f2"><p class="kicker">Code finder</p>
<h2 style="margin:2px 0 6px">Find your error code</h2>
<p style="margin:0 0 12px;color:var(--mut)">Pick your brand, start typing the code on the display, and jump straight to its guide.</p>
<div style="display:flex;gap:8px;flex-wrap:wrap">
<div class="finder" style="flex:0 0 170px;max-width:100%"><select id="fbrand"><option value="">All brands</option>__FINDER_BRANDS__</select></div>
<div class="finder" style="flex:1;min-width:200px"><input id="fcode" type="text" placeholder="Type a code — OE, 4C, F21…" autocomplete="off"><div class="sugg" id="fsugg" style="display:none"></div></div>
<button class="fbtn" id="fgo" style="background:var(--org);color:#fff;border-color:var(--org)">Find my code →</button>
</div></div>
<script>
var FD=__FINDER_DATA__;
var fb=document.getElementById('fbrand'),fc=document.getElementById('fcode'),fs=document.getElementById('fsugg');
function fnorm(s){return s.toUpperCase().replace(/[^A-Z0-9]/g,'');}
function fmatches(){var q=fnorm(fc.value);return FD.filter(function(x){return (fb.value===''||x.b===fb.value)&&(q===''||fnorm(x.c).indexOf(q)===0);});}
function fshow(){var m=fhrefs();if(!fc.value.trim()||!m.length){fs.style.display='none';return;}
fs.innerHTML=m.map(function(x){return '<a href="/'+x.s+'">'+x.c+'<span>'+x.b+' '+x.a+'</span></a>';}).join('');fs.style.display='block';}
function fhrefs(){return fmatches().slice(0,8);}
fc.addEventListener('input',fshow);fb.addEventListener('change',fshow);fc.addEventListener('focus',fshow);
document.addEventListener('click',function(e){if(e.target!==fc&&!fs.contains(e.target))fs.style.display='none';});
function fgo(){var m=fmatches();if(m.length){location.href='/'+m[0].s;}else{document.getElementById('codes').scrollIntoView({behavior:'smooth'});}}
document.getElementById('fgo').addEventListener('click',fgo);
fc.addEventListener('keydown',function(e){if(e.key==='Enter'){e.preventDefault();fgo();}});
</script>
"""
FINDER = FINDER.replace("__FINDER_BRANDS__", FINDER_BRANDS).replace("__FINDER_DATA__", FINDER_DATA)

index_body = f"""
{FINDER}
<p class="kicker" id="brands">Start with your brand</p><h2 style="margin-top:4px">Error codes by brand</h2>
<div class="brandgrid">{hub_links}</div>
<p class="kicker">Free repair tools</p><h2 style="margin-top:4px">Decide before you spend</h2>
<div class="toolgrid">
<a class="toolcard" href="/repair-cost-estimator"><h3>Repair Cost Estimator</h3><p>What a professional typically charges for common repairs — pick your appliance and the job.</p></a>
<a class="toolcard" href="/repair-or-replace"><h3>Repair or Replace?</h3><p>Appliance age plus your repair quote in, a clear verdict out — with the maths shown.</p></a>
<a class="toolcard" href="/symptom-finder"><h3>Symptom Finder</h3><p>No code, just a symptom? Start from what the machine is doing wrong and find the matching codes.</p></a>
</div>
<p class="kicker" id="codes">Most searched right now</p><h2 style="margin-top:4px">Popular error codes</h2>
<div class="grid">{allcards}</div>
<div class="verified"><span>✔</span><span><strong>How we work:</strong> every guide on FixErrorGuide is checked against the manufacturer's own documentation before it is published — no copied forums, no guessed meanings.</span></div>
<div class="note">We are building the most complete, carefully checked error-code database on the web — brand by brand, code by code. Air conditioner codes from LG, Samsung and Daikin are now live, with more brands being added.</div>
{NEWSLETTER}
"""
with open(os.path.join(OUT, "index.html"), "w") as f:
    f.write(page("Appliance Error Codes — Meanings, Causes & Fixes", index_body,
                 "Look up any appliance error code: what it means, likely causes, safe DIY checks and repair costs, by brand.", hero=hero, canonical=f"{SITE_BASE}/"))

# --- Custom 404 page (served by Cloudflare Workers assets with
# not_found_handling="404-page" in wrangler.jsonc) ---
_POPULAR_SLUGS = ["lg-washer-oe-error", "samsung-washer-4c-error",
                  "lg-washer-ue-error", "samsung-washer-5c-error",
                  "lg-washer-ie-error", "lg-dryer-d80-error",
                  "bosch-dishwasher-e15-error", "lg-refrigerator-er-ff-error"]
_by_slug = {i["slug"]: i for i in CODES}
_popular_cards = "".join(
    f'<a data-q="{_by_slug[s]["brand"]} {_by_slug[s]["code"]} {_by_slug[s]["appliance"]}" href="/{s}">'
    f'<span class="br">{_by_slug[s]["brand"]} {_by_slug[s]["appliance"]}</span>'
    f'<span class="cd">{_by_slug[s]["code"]}</span></a>'
    for s in _POPULAR_SLUGS if s in _by_slug)
NOT_FOUND = """
<style>.searchwrap{position:relative;max-width:560px;margin:18px 0;text-align:left}.sugg a.act{background:#fff4ec}.sugg .none{padding:12px 14px;color:var(--mut);font-weight:600}</style>
<p class="kicker">404 — Page not found</p>
<h1 class="ptitle">This page does not exist</h1>
<p>The link you followed may be old, or the page may have moved. Search for your error code instead — type the brand and the code on your display:</p>
<div class="searchwrap"><div class="searchbox" style="box-shadow:0 4px 16px rgba(10,37,64,.12);border:1px solid var(--line)"><input id="q" type="text" placeholder="Try: LG OE, Samsung 4C, UE…" autocomplete="off" role="combobox" aria-expanded="false" aria-controls="qsugg"><button id="qgo" type="button">Find my code</button></div><div class="sugg" id="qsugg" role="listbox" style="display:none"></div></div>
<p class="kicker">Most searched right now</p><h2 style="margin-top:4px">Popular error codes</h2>
<div class="grid">__POPULAR_CARDS__</div>
<div class="note">Or start again from the <a href="/">home page</a>, browse <a href="/#brands">error codes by brand</a>, or send us the code through <a href="/contact">Ask a Fix</a> — unlisted codes go to the top of our research list.</div>
<script>
var QD=__HERO_DATA__;
var qin=document.getElementById('q'),qbox=document.getElementById('qsugg'),qsel=0;
function qnorm(s){return s.toUpperCase().replace(/[^A-Z0-9]/g,'');}
function qmatches(){var words=qin.value.toLowerCase().trim().split(/\\s+/).filter(Boolean);
return QD.filter(function(x){var hay=(x.b+' '+x.c+' '+x.a).toLowerCase();
return words.every(function(w){return hay.split(' ').some(function(t){return t.indexOf(w)===0;})||qnorm(x.c).indexOf(qnorm(w))===0;});}).slice(0,8);}
function qshow(){var m=qmatches();
if(!qin.value.trim()){qbox.style.display='none';qin.setAttribute('aria-expanded','false');return;}
if(!m.length){qbox.innerHTML='<div class="none">No matching code yet — try a brand and code, like LG OE or Samsung 4C</div>';}
else{if(qsel>=m.length)qsel=0;qbox.innerHTML=m.map(function(x,i){return '<a href="/'+x.s+'"'+(i===qsel?' class="act"':'')+'>'+x.b+' '+x.c+'<span>'+x.a+'</span></a>';}).join('');}
qbox.style.display='block';qin.setAttribute('aria-expanded','true');}
qin.addEventListener('input',function(){qsel=0;qshow();});
qin.addEventListener('focus',qshow);
qin.addEventListener('keydown',function(e){var m=qmatches();
if(e.key==='ArrowDown'){e.preventDefault();qsel=Math.min(qsel+1,m.length-1);qshow();}
else if(e.key==='ArrowUp'){e.preventDefault();qsel=Math.max(qsel-1,0);qshow();}
else if(e.key==='Enter'){e.preventDefault();if(m.length)location.href='/'+m[qsel].s;}
else if(e.key==='Escape'){qbox.style.display='none';qin.setAttribute('aria-expanded','false');}});
document.getElementById('qgo').addEventListener('click',function(){var m=qmatches();if(m.length&&qin.value.trim())location.href='/'+m[0].s;else qin.focus();});
document.addEventListener('click',function(e){if(e.target!==qin&&!qbox.contains(e.target)){qbox.style.display='none';qin.setAttribute('aria-expanded','false');}});
</script>
"""
NOT_FOUND = NOT_FOUND.replace("__POPULAR_CARDS__", _popular_cards).replace("__HERO_DATA__", FINDER_DATA)
with open(os.path.join(OUT, "404.html"), "w") as f:
    f.write(page("Page Not Found", NOT_FOUND,
                 "This page does not exist on FixErrorGuide. Search for your appliance error code or browse popular codes by brand."))

ABOUT = f"""
<p class="kicker">About us</p>
<h1 class="ptitle">FixErrorGuide — repair knowledge, minus the guesswork</h1>
<p>FixErrorGuide exists for one moment: your washer, dryer or dishwasher stops, flashes a code you have never seen, and you have to decide — fix it yourself, or pay for a service call? We turn that code into a clear answer: what it means, what most likely caused it, what you can safely check yourself in the next 20 minutes, and what a fair repair should cost if you do call a professional.</p>
<h2>By the numbers</h2>
<div class="stats" style="justify-content:flex-start">
<div class="stat" style="background:#eef3fa;border-color:var(--line)"><b style="color:var(--navy)">{len(CODES)}+</b><span style="color:var(--mut)">codes decoded so far</span></div>
<div class="stat" style="background:#eef3fa;border-color:var(--line)"><b style="color:var(--navy)">{len(brands)}</b><span style="color:var(--mut)">brands, growing weekly</span></div>
<div class="stat" style="background:#eef3fa;border-color:var(--line)"><b style="color:var(--navy)">100%</b><span style="color:var(--mut)">checked vs manufacturer docs</span></div>
</div>
<h2>How every guide is made</h2>
<ul><li><strong>Source first:</strong> the meaning of every code is taken from the manufacturer's own documentation for that brand — never copied from forums.</li>
<li><strong>Causes ranked:</strong> the most common cause comes first, because that is what it usually is.</li>
<li><strong>Safety boundaries:</strong> each guide separates safe owner checks from jobs that need a technician, and says so plainly.</li>
<li><strong>Honest costs:</strong> typical US repair ranges, parts and labour, so a quote can be judged before anyone is paid.</li></ul>
<h2>What we cover</h2>
<p>Washing machines, dryers, dishwashers, refrigerators, ovens and ranges, and now air conditioners — added brand by brand, code by code. New guides are published every week.</p>
{NEWSLETTER}
"""
with open(os.path.join(OUT, "about.html"), "w") as f:
    f.write(page("About FixErrorGuide", ABOUT, "About FixErrorGuide: how our appliance error-code guides are researched, verified and written.", canonical=f"{SITE_BASE}/about"))
urls.append("about.html")

FAQS = [
 ("My machine shows a code that is not listed here. What do I do?",
  "Codes grow with every model year, and we add new ones weekly. Note the exact code and your model number, check your user manual's troubleshooting table, and send us the code through the Ask a Fix page — unlisted codes go to the top of our research list."),
 ("Is it safe to keep running the machine with an error code showing?",
  "For balance (UE) and suds (SUD) codes, yes after fixing the load or letting suds settle. For leak (LC/LE), overflow (FE) or any burning smell, stop immediately, unplug the machine and close the water taps."),
 ("Why do repair costs vary so much between quotes?",
  "Labour rates differ by city, and some faults share one code. Every guide here gives the typical range for parts and labour, so you can tell a fair quote from an inflated one before you agree to anything."),
 ("Are your guides copied from the manufacturers' websites?",
  "No. Meanings are verified against manufacturer documentation, then rewritten as ranked causes, safe step-by-step checks and cost guidance — the parts manuals never give you."),
 ("The code cleared after unplugging. Is the machine fixed?",
  "Maybe — a reset clears one-off glitches. If the same code returns within a few cycles, treat it as a real fault and follow the guide for that code."),
 ("Do you sell parts or send technicians?",
  "Not today. FixErrorGuide is an independent information site; our guides tell you honestly when a job is DIY-safe and when to hire a local professional."),
]
faq_items = "".join(f'<div class="card"><h3 style="margin:0 0 6px;font-size:17px">{html.escape(q)}</h3><p style="margin:0">{html.escape(a)}</p></div>' for q, a in FAQS)
FAQ = f"""
<p class="kicker">Good questions</p>
<h1 class="ptitle">Frequently asked questions</h1>
{faq_items}
{NEWSLETTER}
"""
FAQ += '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
    "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQS]},
    ensure_ascii=False) + "</script>"
with open(os.path.join(OUT, "faq.html"), "w") as f:
    f.write(page("FAQ — Appliance Error Codes", FAQ, "Answers to the most common questions about appliance error codes, safety, repair costs and how FixErrorGuide works.", canonical=f"{SITE_BASE}/faq"))
urls.append("faq.html")

BRAND_CODES = {}
for _c in CODES:
    BRAND_CODES.setdefault(_c["brand"], []).append(_c["code"])
ASK_BRANDS = ["LG", "Samsung", "Whirlpool", "Maytag", "Bosch", "GE", "Frigidaire", "Kenmore", "Electrolux", "Haier", "Other"]
BRAND_OPTIONS = "".join(f'<option value="{b}">{b}</option>' for b in ASK_BRANDS)
FIELD = "width:100%;padding:10px;border:1px solid var(--line);border-radius:9px;font-size:15px;background:#fff"
CONTACT = """
<p class="kicker">Ask a fix</p>
<h1 class="ptitle">Tell us your code — we will decode it</h1>
<p>Machine showing a code we have not covered yet, or a guide that did not solve it? Send the details below. Unlisted codes go to the top of our research list, and the answer is published as a new guide for everyone.</p>
<div class="card"><form action="https://formsubmit.co/fixerrorguide@gmail.com" method="POST">
<input type="hidden" name="_subject" value="Error code question from FixErrorGuide">
<input type="hidden" name="_template" value="table">
<input type="hidden" name="_captcha" value="false">
<input type="hidden" name="_next" value="https://fixerrorguide.com/ask-thanks">
<p><label><strong>Brand</strong></label><br><select name="brand" id="askbrand" required style="__FIELD__"><option value="" selected disabled>Choose your brand</option>__BRAND_OPTIONS__</select></p>
<p><label><strong>Error code shown</strong></label><br><select name="code" id="askcode" style="__FIELD__"><option value="" selected>Choose the brand first</option></select><input name="code if not listed" style="__FIELD__;margin-top:8px" placeholder="Or type the code exactly as shown on the display"></p>
<p><label><strong>Model number (if you know it)</strong></label><br><input name="model" style="__FIELD__" placeholder="On a sticker inside the door"></p>
<p><label><strong>What happened?</strong></label><br><textarea name="message" id="askmsg" rows="4" style="__FIELD__" placeholder="When does the code appear? Any noise, leaks or smells?"></textarea></p>
<p><label><strong>Your email (optional)</strong></label><br><input type="email" name="email" style="__FIELD__" placeholder="Only if you want the answer sent to you as well"></p>
<button type="submit" style="background:var(--org);color:#fff;border:0;border-radius:10px;padding:12px 22px;font-weight:700;font-family:'Archivo';cursor:pointer;font-size:15px">Send my question</button>
</form></div>
<div class="note">Your question lands straight in our inbox — no email app needed. We read every question; the most-asked codes become full guides.</div>
<script>
var BRAND_CODES = __BRAND_CODES_JSON__;
var bsel=document.getElementById('askbrand'),csel=document.getElementById('askcode');
bsel.addEventListener('change',function(){
  var codes=BRAND_CODES[bsel.value]||[];
  csel.innerHTML='';
  var first=document.createElement('option');first.value='';
  first.textContent=codes.length?'Pick the code on your display':'Not covered yet — type the code below';
  csel.appendChild(first);
  codes.forEach(function(cd){var o=document.createElement('option');o.value=cd;o.textContent=cd;csel.appendChild(o);});
  var other=document.createElement('option');other.value='Not listed';other.textContent='Not listed here';csel.appendChild(other);
});
(function(){
  var q=new URLSearchParams(location.search);
  if(q.get('type')!=='report')return;
  var b=q.get('brand')||'',cd=q.get('code')||'';
  if(b&&bsel.querySelector('option[value="'+b+'"]')){bsel.value=b;bsel.dispatchEvent(new Event('change'));}
  if(cd&&csel.querySelector('option[value="'+cd+'"]')){csel.value=cd;}
  var m=document.getElementById('askmsg');
  if(m){m.value='Report — missing or incorrect code:\n\nBrand: '+b+'\nCode shown: '+cd+'\nWhat is wrong: ';}
})();
</script>
"""
CONTACT = (CONTACT.replace("__BRAND_OPTIONS__", BRAND_OPTIONS)
                  .replace("__BRAND_CODES_JSON__", json.dumps(BRAND_CODES))
                  .replace("__FIELD__", FIELD))
with open(os.path.join(OUT, "contact.html"), "w") as f:
    f.write(page("Ask a Fix — Contact FixErrorGuide", CONTACT, "Ask FixErrorGuide about an appliance error code: send your brand, code and model and we will research it.", canonical=f"{SITE_BASE}/contact"))
urls.append("contact.html")

THANKS_BODY = """
<p class="kicker">Newsletter</p>
<h1 class="ptitle">Almost done — check your inbox</h1>
<p>We just sent a confirmation email to the address you entered. Click the link inside it and your subscription is complete. That extra click is what keeps anyone else from signing you up without your permission.</p>
<p>No email after a few minutes? Check your Promotions or Spam folder, and drag it into your main inbox so the weekly issue reaches you.</p>
<div class="card"><p style="margin:0 0 8px"><strong>While you wait, grab your cheat sheet now:</strong></p>
<p style="margin:0"><a href="/washer-error-code-cheat-sheet.pdf">Download the Washer Error Code Cheat Sheet (PDF)</a> — every LG and Samsung washer code on one printable page.</p></div>
"""
with open(os.path.join(OUT, "thanks.html"), "w") as f:
    f.write(page("Almost done — check your inbox", THANKS_BODY, "Confirm your FixErrorGuide newsletter subscription.", canonical=f"{SITE_BASE}/thanks")
            .replace('<meta name="description"', '<meta name="robots" content="noindex">\n<meta name="description"', 1))

CONFIRMED_BODY = """
<p class="kicker">Newsletter</p>
<h1 class="ptitle">You're in — welcome to FixError Guide</h1>
<p>Your subscription is confirmed. One email a week: one error code decoded in plain English, one fix you can safely do yourself, and what a technician would charge if you can't. No spam, ever, and one click unsubscribes you.</p>
<div class="card"><p style="margin:0 0 8px"><strong>Your free cheat sheet:</strong></p>
<p style="margin:0"><a href="/washer-error-code-cheat-sheet.pdf">Download the Washer Error Code Cheat Sheet (PDF)</a> — print it and keep it near the washer.</p></div>
<p>Machine showing a code right now? Start with the <a href="/lg-washer-error-codes">LG codes</a> or the <a href="/samsung-washer-error-codes">Samsung codes</a>.</p>
"""
with open(os.path.join(OUT, "confirmed.html"), "w") as f:
    f.write(page("You're in — subscription confirmed", CONFIRMED_BODY, "Your FixErrorGuide newsletter subscription is confirmed.", canonical=f"{SITE_BASE}/confirmed")
            .replace('<meta name="description"', '<meta name="robots" content="noindex">\n<meta name="description"', 1))

ASK_THANKS_BODY = """
<p class="kicker">Ask a fix</p>
<h1 class="ptitle">Thanks — your question is in</h1>
<p>Your question just landed in our inbox. We read every single one; unlisted codes go to the top of our research list, and the most-asked codes become full published guides for everyone.</p>
<div class="card"><p style="margin:0 0 8px"><strong>While you wait:</strong></p>
<p style="margin:0">Browse the <a href="/lg-washer-error-codes">LG codes</a> or the <a href="/samsung-washer-error-codes">Samsung codes</a>, or grab the free <a href="/washer-error-code-cheat-sheet.pdf">Washer Error Code Cheat Sheet (PDF)</a> — every covered code on one printable page.</p></div>
"""
with open(os.path.join(OUT, "ask-thanks.html"), "w") as f:
    f.write(page("Thanks — your question is in", ASK_THANKS_BODY, "Thank you for your FixErrorGuide question.", canonical=f"{SITE_BASE}/ask-thanks")
            .replace('<meta name="description"', '<meta name="robots" content="noindex">\n<meta name="description"', 1))

PRIVACY = """
<p class="kicker">Legal</p>
<h1 class="ptitle">Privacy Policy</h1>
<p><strong>Last updated: December 6, 2026</strong></p>
<p>FixErrorGuide (fixerrorguide.com) is an independent information site that explains home appliance error codes. This page explains what data we collect when you visit, how it is used, and the choices you have. If anything here is unclear, contact us through the <a href="/contact">Ask a Fix page</a> or by email at <a href="mailto:fixerrorguide@gmail.com">fixerrorguide@gmail.com</a>.</p>
<h2>What we collect</h2>
<p>We do not ask you to create an account, and we never ask for payment details. The data connected with your visit is limited to:</p>
<ul>
<li><strong>Usage data (Google Analytics):</strong> pages visited, time on page, approximate location (country/city level), device and browser type, and the site that referred you. This is collected through cookies set by Google Analytics so we can see which guides are useful and which ones need work.</li>
<li><strong>Information you send us:</strong> anything you type into the Ask a Fix form, or the email address you give when you sign up for the newsletter (see below).</li>
</ul>
<h2>Advertising and cookies</h2>
<p>We use Google AdSense to show ads on this site. Google and other third-party vendors use cookies — including the DoubleClick cookie — to serve ads based on your prior visits to this website and to other websites. This means you may see ads related to sites you have visited before.</p>
<p>You can opt out of personalised advertising at any time:</p>
<ul>
<li>In <a href="https://www.google.com/settings/ads" target="_blank" rel="noopener">Google Ads Settings</a>, where you can turn off ad personalisation for your Google account and devices.</li>
<li>At <a href="https://www.aboutads.info/choices/" target="_blank" rel="noopener">aboutads.info/choices</a>, where you can opt out of interest-based ads from many advertising companies at once.</li>
<li>In your browser settings, where you can block or delete cookies altogether. Every guide on this site works fine with cookies blocked.</li>
</ul>
<p>We do not control cookies set by third-party advertisers, and their use of data is governed by their own privacy policies.</p>
<h2>The Ask a Fix form</h2>
<p>The Ask a Fix form is delivered to us by FormSubmit, a form-handling service, which emails your submission to our inbox. A submission includes the brand, error code, model number and description you enter, plus your email address if you choose to provide one. We use submissions only to research and answer questions and to write new guides; published guides never include your name or email address. We do not sell form submissions or share them with anyone else.</p>
<h2>The newsletter</h2>
<p>If you subscribe, your email address is stored with Buttondown, our newsletter provider, and is used only to send you the weekly FixErrorGuide email and the free cheat sheets. Every email includes an unsubscribe link, and unsubscribing removes you from the list. We never sell or rent our subscriber list.</p>
<h2>We never sell your data</h2>
<p>We do not sell, rent or trade personal information to anyone. The services named on this page (Google Analytics, Google AdSense, FormSubmit and Buttondown) process data only to provide analytics, advertising, form delivery and email delivery for this site.</p>
<h2>Children's privacy</h2>
<p>FixErrorGuide is written for adult homeowners and is not directed at children under 13. We do not knowingly collect personal information from children under 13; if you believe a child has sent us personal information, contact us and we will delete it.</p>
<h2>Changes to this policy</h2>
<p>If we change how we handle data, we will update this page and change the "last updated" date at the top.</p>
<h2>Contact</h2>
<p>Questions about this policy: use the <a href="/contact">Ask a Fix page</a> or email <a href="mailto:fixerrorguide@gmail.com">fixerrorguide@gmail.com</a>.</p>
"""
with open(os.path.join(OUT, "privacy.html"), "w") as f:
    f.write(page("Privacy Policy", PRIVACY, "FixErrorGuide privacy policy: what data we collect, how Google Analytics and AdSense cookies work, and how to opt out of personalised ads.", canonical=f"{SITE_BASE}/privacy"))
urls.append("privacy.html")

# ---------------- Free tools: cost estimator, repair-or-replace, symptom finder (Dec 2026) ----------------
EST_DISCLAIMER = ("Estimates only: typical US professional repair ranges (parts and labour), in line with the "
                  "per-code cost guidance published across this site. Your actual quote varies by region, brand, "
                  "model and the exact fault found — always have the diagnosis confirmed before agreeing to a repair.")

REPAIR_JOBS = {
 "Washer": [
  ("Drain pump replacement", "$120–$250", "The usual fix for drain errors (LG OE, Samsung 5C, Whirlpool F21) once the filter and hose are clear."),
  ("Door lock replacement", "$120–$230", "For doors that will not lock or unlock (LG dE, Samsung dC, Whirlpool F/dL and F22)."),
  ("Water inlet valve replacement", "$130–$250", "For slow filling, no filling, or a valve stuck open (LG IE/FE, Samsung 4C, Whirlpool F20)."),
  ("Drive belt replacement", "$100–$200", "Top-loaders and older models: drum stops turning while the motor still runs."),
  ("Suspension rods / dampers", "$100–$220", "For constant unbalanced-load errors (LG UE, Samsung UE) on balanced loads."),
  ("Control board replacement", "$250–$450", "Dead controls, random codes, or faults that survive every part test. The priciest common washer repair."),
 ],
 "Dryer": [
  ("Heating element replacement", "$150–$300", "The most common reason a dryer runs but produces no heat."),
  ("Thermal fuse replacement", "$80–$150", "A one-time safety fuse that blows when the dryer overheats — often a sign the vent is clogged."),
  ("Drive belt replacement", "$100–$180", "Motor runs but the drum does not tumble; a snapped belt is the classic cause."),
  ("Drum rollers / idler pulley", "$100–$220", "For loud thumping, rumbling or squealing while the drum turns."),
  ("Door switch replacement", "$90–$160", "Dryer will not start even though the door looks shut."),
  ("Control board replacement", "$250–$450", "Dead panel or erratic cycles after simpler causes are ruled out."),
 ],
 "Dishwasher": [
  ("Drain pump replacement", "$150–$300", "Standing water in the tub bottom that a filter clean does not fix."),
  ("Water inlet valve replacement", "$130–$250", "Dishwasher will not fill, or fills very slowly."),
  ("Heating element replacement", "$150–$280", "Dishes come out cold and wet; water never gets hot."),
  ("Door latch replacement", "$100–$200", "Cycle will not start because the door will not register as closed."),
  ("Spray arm replacement", "$80–$160", "Cracked or clogged arms that leave dishes dirty."),
  ("Control board replacement", "$250–$450", "Dead controls or cycles that stop mid-way with no other cause found."),
 ],
 "Fridge": [
  ("Start relay replacement", "$90–$180", "Clicking sounds and a compressor that will not start — often a cheap part."),
  ("Evaporator fan motor replacement", "$150–$300", "Freezer cold but the fridge section warm, or a loud fan noise."),
  ("Defrost heater / thermostat", "$150–$280", "Heavy frost build-up that chokes airflow between freezer and fridge."),
  ("Water inlet valve (ice maker)", "$130–$250", "Ice maker or water dispenser stopped filling."),
  ("Control board replacement", "$250–$500", "Erratic temperatures or a dead display after simpler causes are ruled out."),
  ("Compressor replacement", "$600–$1,200", "The most expensive fridge repair — at this price, replacing the fridge usually wins."),
 ],
 "Oven": [
  ("Bake igniter replacement (gas)", "$150–$300", "Oven will not heat, or takes far too long to preheat."),
  ("Heating element replacement (electric)", "$120–$250", "Element visibly blistered or broken, or no heat on bake/broil."),
  ("Temperature sensor replacement", "$120–$220", "Oven runs far hotter or cooler than the dial says."),
  ("Door gasket replacement", "$90–$180", "Heat leaking around the door; the kitchen gets hot and food cooks unevenly."),
  ("Thermal fuse replacement", "$100–$200", "Oven completely dead after a self-clean cycle is the classic case."),
  ("Control board replacement", "$250–$500", "Dead display, error codes that will not clear, or random shutdowns."),
 ],
}

APPLIANCE_FACTS = {
 "Washer":     dict(life=11, repl="$500–$1,200", mid=800),
 "Dryer":      dict(life=13, repl="$450–$1,100", mid=750),
 "Dishwasher": dict(life=10, repl="$400–$900", mid=650),
 "Fridge":     dict(life=14, repl="$900–$2,500", mid=1500),
 "Oven":       dict(life=15, repl="$500–$1,500", mid=900),
}

# --- Repair Cost Estimator page ---
est_tables = ""
for app, jobs in REPAIR_JOBS.items():
    rows = "".join(f"<tr><td>{html.escape(j)}</td><td style='white-space:nowrap'><strong>{r}</strong></td><td>{html.escape(n)}</td></tr>" for j, r, n in jobs)
    est_tables += f'<h2>{app} repair costs</h2><table class="data"><tr><th>Repair job</th><th>Typical cost</th><th>Good to know</th></tr>{rows}</table>'
ESTIMATOR = f"""
<p class="kicker">Free tool</p>
<h1 class="ptitle">Appliance Repair Cost Guide</h1>
<p>What does a professional repair actually cost? Pick your appliance and the job, and see the typical US price range — parts and labour included — before you agree to anyone's quote.</p>
<div class="card"><div style="display:flex;gap:10px;flex-wrap:wrap">
<div style="flex:1;min-width:180px"><label><strong>Appliance</strong></label><br><select class="fin" id="estApp"></select></div>
<div style="flex:2;min-width:220px"><label><strong>Repair job</strong></label><br><select class="fin" id="estJob"></select></div>
</div>
<div id="estOut" style="margin-top:16px"></div></div>
<script>
var EJ=__EST_JSON__;
var ea=document.getElementById('estApp'),ej=document.getElementById('estJob'),eo=document.getElementById('estOut');
Object.keys(EJ).forEach(function(a){{var o=document.createElement('option');o.value=a;o.textContent=a;ea.appendChild(o);}});
function estJobs(){{ej.innerHTML='';EJ[ea.value].forEach(function(j,i){{var o=document.createElement('option');o.value=i;o.textContent=j[0];ej.appendChild(o);}});estShow();}}
function estShow(){{var j=EJ[ea.value][ej.value];eo.innerHTML='<p style="margin:0;font-size:15px;color:var(--mut)">Typical professional cost</p><p style="margin:2px 0 6px;font-family:Archivo;font-weight:900;font-size:30px;color:var(--navy)">'+j[1]+'</p><p style="margin:0">'+j[2]+'</p>';}}
ea.addEventListener('change',estJobs);ej.addEventListener('change',estShow);estJobs();
</script>
{est_tables}
<div class="note">{EST_DISCLAIMER}</div>
<p>Repair quote higher than the machine is worth? Run it through our <a href="/repair-or-replace">Repair or Replace? tool</a> before you decide.</p>
{NEWSLETTER}
"""
ESTIMATOR = ESTIMATOR.replace("__EST_JSON__", json.dumps(REPAIR_JOBS))
with open(os.path.join(OUT, "repair-cost-estimator.html"), "w") as f:
    f.write(page("Appliance Repair Cost Guide — Typical US Prices by Job", ESTIMATOR,
                 "Appliance repair cost guide: typical US professional prices for common washer, dryer, dishwasher, fridge and oven repairs.", canonical=f"{SITE_BASE}/repair-cost-estimator"))
urls.append("repair-cost-estimator.html")

# --- Repair or Replace page ---
fact_rows = "".join(f"<tr><td>{a}</td><td>~{v['life']} years</td><td>{v['repl']}</td></tr>" for a, v in APPLIANCE_FACTS.items())
REPORREP = f"""
<p class="kicker">Free tool</p>
<h1 class="ptitle">Repair or Replace?</h1>
<p>The repair industry's rule of thumb: if an appliance is past half its expected life <em>and</em> the repair costs more than half the price of a new one, replace it. Enter your numbers and get a clear verdict — with the maths shown.</p>
<div class="card"><div style="display:flex;gap:10px;flex-wrap:wrap">
<div style="flex:1;min-width:170px"><label><strong>Appliance</strong></label><br><select class="fin" id="rrApp"></select></div>
<div style="flex:1;min-width:130px"><label><strong>Age (years)</strong></label><br><input class="fin" id="rrAge" type="number" min="0" max="40" step="1" placeholder="e.g. 8"></div>
<div style="flex:1;min-width:150px"><label><strong>Repair quote ($)</strong></label><br><input class="fin" id="rrCost" type="number" min="0" step="10" placeholder="e.g. 300"></div>
</div>
<p style="margin:14px 0 0"><button class="fbtn" id="rrGo" style="background:var(--org);color:#fff;border-color:var(--org)">Get my verdict →</button></p>
<div id="rrOut"></div></div>
<script>
var RF=__FACT_JSON__;
var ra=document.getElementById('rrApp');
Object.keys(RF).forEach(function(a){{var o=document.createElement('option');o.value=a;o.textContent=a;ra.appendChild(o);}});
document.getElementById('rrGo').addEventListener('click',function(){{
var f=RF[ra.value],age=parseFloat(document.getElementById('rrAge').value),cost=parseFloat(document.getElementById('rrCost').value),out=document.getElementById('rrOut');
if(isNaN(age)||isNaN(cost)){{out.innerHTML='<div class="note" style="margin-top:14px">Enter the appliance age and your repair quote to get a verdict.</div>';return;}}
var agePct=Math.round(age/f.life*100),costPct=Math.round(cost/f.mid*100),cls,title;
if(age>=f.life||cost>=f.mid){{cls='repl';title='Replace it';}}
else if(agePct>50&&costPct>50){{cls='repl';title='Lean: replace';}}
else if(agePct>50||costPct>50){{cls='mid';title='Borderline — repair only if the machine is otherwise solid';}}
else{{cls='rep';title='Repair it';}}
out.innerHTML='<div class="verdict '+cls+'"><h3>'+title+'</h3>'
+'<p style="margin:0 0 6px">Your '+ra.value.toLowerCase()+' is <strong>'+age+' years old</strong> — about <strong>'+agePct+'%</strong> of its typical '+f.life+'-year lifespan.</p>'
+'<p style="margin:0 0 6px">The repair quote of <strong>$'+cost+'</strong> is about <strong>'+costPct+'%</strong> of a typical replacement ('+f.repl+', midpoint $'+f.mid+').</p>'
+'<p style="margin:0">'+(cls==='rep'?'Both numbers are on the healthy side of the rule of thumb — a repair should buy you several more good years.':cls==='repl'?'Both numbers argue against sinking more money into this machine — put the repair budget toward a replacement instead.':'One number is past the halfway mark and the other is not. Repairing makes sense if the machine has been reliable and the fault is a simple wear part (belt, pump, fuse); lean toward replacing if it has needed repairs before.')+'</p></div>';
}});
</script>
<h2>Expected lifespans &amp; replacement prices</h2>
<table class="data"><tr><th>Appliance</th><th>Typical lifespan</th><th>Typical new price (US)</th></tr>{fact_rows}</table>
<div class="note">{EST_DISCLAIMER} Lifespans are industry averages for major home appliances; premium and budget models vary either side of them.</div>
<p>Not sure what the repair itself should cost? Check the <a href="/repair-cost-estimator">Repair Cost Estimator</a> first.</p>
{NEWSLETTER}
"""
REPORREP = REPORREP.replace("__FACT_JSON__", json.dumps(APPLIANCE_FACTS))
with open(os.path.join(OUT, "repair-or-replace.html"), "w") as f:
    f.write(page("Repair or Replace? — The 50% Rule Calculator", REPORREP,
                 "Should you repair or replace your appliance? Enter its age and your repair quote for a verdict based on expected lifespan and replacement cost.", canonical=f"{SITE_BASE}/repair-or-replace"))
urls.append("repair-or-replace.html")

# --- Symptom Finder page (washer codes we actually cover) ---
BY_SLUG = {c["slug"]: c for c in CODES}
SYMPTOMS = [
 ("Won't drain — water left in the drum", "The cycle ends (or stops) with water still sitting in the drum.", ["lg-washer-oe-error", "samsung-washer-5c-error", "whirlpool-washer-f21-error"]),
 ("Unbalanced load — won't spin properly", "The washer rocks, walks, or gives up before the spin and the laundry comes out soaking.", ["lg-washer-ue-error", "samsung-washer-ue-error"]),
 ("Door won't lock — cycle won't start", "You close the door, press start, and nothing happens — or a door code appears.", ["lg-washer-de-error", "samsung-washer-dc-error", "whirlpool-washer-fdl-error", "whirlpool-washer-f22-error"]),
 ("Leaking water", "Water on the floor, or the machine reports a leak in its base.", ["samsung-washer-lc-error"]),
 ("Fills slowly — or not at all", "The drum takes forever to fill, or the cycle stops soon after starting.", ["lg-washer-ie-error", "samsung-washer-4c-error", "whirlpool-washer-f20-error"]),
 ("Overfilling — too much water", "The water level rises higher than it should, or keeps rising.", ["lg-washer-fe-error"]),
 ("Too many suds", "Foam everywhere, and the machine pauses or extends the cycle to clear it.", ["samsung-washer-sud-error"]),
 ("Drum won't turn — motor problem", "The drum will not rotate, or the machine stops with a motor error.", ["lg-washer-le-error"]),
 ("Buttons locked — control lock is on", "The panel will not respond to any button presses.", ["lg-washer-cl-error"]),
 ("Water level sensor fault", "The machine misjudges the water level, drains oddly, or stops with a sensor error.", ["lg-washer-pe-error", "samsung-washer-1e-error"]),
 ("Heating / temperature sensor fault", "Hot washes fail, or the machine stops during the heating phase.", ["lg-washer-te-error"]),
]
sym_blocks = ""
for title, desc, slugs in SYMPTOMS:
    links = "".join(f'<a href="/{s}"><span class="br">{BY_SLUG[s]["brand"]} {BY_SLUG[s]["appliance"]}</span><span class="cd">{BY_SLUG[s]["code"]}</span></a>' for s in slugs)
    sym_blocks += f'<div class="card"><h3 style="margin:0 0 4px;font-size:18px">{html.escape(title)}</h3><p style="margin:0 0 10px;color:var(--mut)">{html.escape(desc)}</p><div class="grid" style="margin:0">{links}</div></div>'
SYMFINDER = f"""
<p class="kicker">Free tool</p>
<h1 class="ptitle">Symptom Finder — Washers</h1>
<p>No code on the display, or not sure what the code means? Start from what the machine is actually doing. Pick the symptom that matches, and we will show you the error codes that cause it — every one a guide we have checked against the manufacturer's documentation.</p>
{sym_blocks}
<div class="note">Seeing a code that is not here yet? Send it through <a href="/contact">Ask a Fix</a> — unlisted codes go to the top of our research list.</div>
{NEWSLETTER}
"""
with open(os.path.join(OUT, "symptom-finder.html"), "w") as f:
    f.write(page("Symptom Finder — Washer Problems & Their Error Codes", SYMFINDER,
                 "Washer symptom finder: match what your machine is doing — won't drain, won't spin, leaks — to the error codes that cause it.", canonical=f"{SITE_BASE}/symptom-finder"))
urls.append("symptom-finder.html")

with open(os.path.join(OUT, "sitemap.xml"), "w") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
            "".join(f"<url><loc>{SITE_BASE}/{'' if u == 'index.html' else u[:-5]}</loc></url>\n" for u in urls) + "</urlset>")
with open(os.path.join(OUT, "robots.txt"), "w") as f:
    f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE_BASE}/sitemap.xml\n")
with open(os.path.join(OUT, "logo.svg"), "w") as f:
    f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><rect x="2" y="2" width="44" height="44" rx="11" fill="#ff6b1a"/><path d="M30.6 12.2a7.4 7.4 0 0 0-6.9 9.6L12 33.5a4.14 4.14 0 1 0 5.9 5.9l11.6-11.7a7.4 7.4 0 0 0 9.7-7l-4.9 4.9-3.3-1-1-3.3 4.6-4.9z" fill="#fff"/></svg>')

# --- images pilot (2026-12-06): local image assets, copied into the build output ---
SAMSUNG_5C_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400" role="img" aria-label="Illustration of a washing machine control panel showing error code 5C">'
'<rect width="640" height="400" fill="#f3f6fb"/>'
'<rect x="180" y="36" width="280" height="328" rx="18" fill="#ffffff" stroke="#dde6f2" stroke-width="2"/>'
'<line x1="180" y1="106" x2="460" y2="106" stroke="#dde6f2" stroke-width="2"/>'
'<circle cx="222" cy="71" r="17" fill="#eef3fa" stroke="#5a6b82" stroke-width="2"/><line x1="222" y1="71" x2="222" y2="58" stroke="#5a6b82" stroke-width="3"/>'
'<rect x="292" y="54" width="96" height="36" rx="6" fill="#0a2540"/>'
'<text x="340" y="82" text-anchor="middle" font-family="\'Courier New\',monospace" font-weight="bold" font-size="27" fill="#ff6b1a">5C</text>'
'<circle cx="412" cy="64" r="6" fill="#dde6f2"/><circle cx="436" cy="64" r="6" fill="#dde6f2"/>'
'<rect x="404" y="78" width="40" height="5" rx="2.5" fill="#1428a0"/>'
'<circle cx="320" cy="228" r="84" fill="#182638"/>'
'<circle cx="320" cy="228" r="84" fill="none" stroke="#5a6b82" stroke-width="10"/>'
'<circle cx="320" cy="228" r="58" fill="#0e3a66"/>'
'<path d="M282 200a46 46 0 0 1 30-16" fill="none" stroke="#7fb2e0" stroke-width="7" stroke-linecap="round" opacity="0.7"/>'
'<rect x="194" y="318" width="46" height="28" rx="4" fill="#f3f6fb" stroke="#dde6f2" stroke-width="2"/>'
'<rect x="188" y="312" width="58" height="40" rx="7" fill="none" stroke="#ff6b1a" stroke-width="2.5" stroke-dasharray="6 5"/>'
'<rect x="398" y="326" width="46" height="12" rx="6" fill="#eef3fa"/>'
'</svg>')
IMG_SRC = os.path.join(os.path.dirname(__file__), "assets", "images")
IMG_OUT = os.path.join(OUT, "images")
os.makedirs(IMG_OUT, exist_ok=True)
import glob as _glob
for _p in _glob.glob(os.path.join(IMG_SRC, "display-*.webp")):
    shutil.copyfile(_p, os.path.join(IMG_OUT, os.path.basename(_p)))
with open(os.path.join(IMG_OUT, "samsung-washer-5c-display.svg"), "w") as f:
    f.write(SAMSUNG_5C_SVG)

# --- cheat-sheet PDFs (rule 2026-12-15: regenerate with every new code batch) ---
from make_cheatsheets import build_cheatsheets
build_cheatsheets(CODES)

print(f"Generated {len(urls)} pages:", ", ".join(urls))
