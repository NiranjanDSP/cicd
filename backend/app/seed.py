"""Automatic database initialization and realistic demonstration data seeding."""

import random
from datetime import UTC, date, datetime, timedelta

from sqlalchemy.orm import Session

from app.auth import hash_password
from app.models import Alert, Equipment, Maintenance, Telemetry, User
from app.services.health_evaluator import evaluate_equipment_health

DEMO_USERS = [
    {
        "email": "admin@equippulse.demo",
        "full_name": "Arvind Menon (Operations Admin)",
        "role": "admin",
        "password": "Admin@123",
    },
    {
        "email": "manager@equippulse.demo",
        "full_name": "Priya Nair (Site Manager)",
        "role": "site_manager",
        "password": "Manager@123",
    },
    {
        "email": "engineer@equippulse.demo",
        "full_name": "Karthik Subramanian (Maintenance Engineer)",
        "role": "maintenance_engineer",
        "password": "Engineer@123",
    },
]

# 30 realistic construction equipment units across Chennai, Coimbatore, and Bengaluru
SAMPLE_EQUIPMENT = [
    # Chennai (10 units)
    (
        "EQ-CHN-001",
        "Hydraulic Excavator 320D",
        "Excavator",
        "Caterpillar",
        "CAT 320D2",
        "Chennai",
        "2022-03-15",
        3420.5,
        "Operational",
        84.0,
    ),
    (
        "EQ-CHN-002",
        "Tower Crane TC-6013",
        "Crane",
        "Liebherr",
        "130 EC-B 6",
        "Chennai",
        "2021-07-10",
        4890.0,
        "Operational",
        79.5,
    ),
    (
        "EQ-CHN-003",
        "Diesel Generator 500kVA",
        "Generator",
        "Cummins",
        "C500D5",
        "Chennai",
        "2023-01-20",
        1980.2,
        "Operational",
        88.0,
    ),
    (
        "EQ-CHN-004",
        "Crawler Bulldozer D6R",
        "Bulldozer",
        "Caterpillar",
        "CAT D6R2",
        "Chennai",
        "2020-11-05",
        5610.0,
        "Needs Attention",
        61.0,
    ),
    (
        "EQ-CHN-005",
        "Wheel Loader L120H",
        "Loader",
        "Volvo",
        "L120H",
        "Chennai",
        "2022-08-12",
        2740.0,
        "Operational",
        81.0,
    ),
    (
        "EQ-CHN-006",
        "Transit Concrete Mixer 8m3",
        "Concrete Mixer",
        "Schwing Stetter",
        "AM 8 SHC",
        "Chennai",
        "2023-04-18",
        1620.5,
        "Operational",
        76.0,
    ),
    (
        "EQ-CHN-007",
        "Long-Reach Excavator ZX350",
        "Excavator",
        "Hitachi",
        "ZX350LC-5G",
        "Chennai",
        "2021-05-22",
        4120.0,
        "Under Maintenance",
        45.0,
    ),
    (
        "EQ-CHN-008",
        "All-Terrain Mobile Crane 80T",
        "Crane",
        "Tadano",
        "ATF 80G-4",
        "Chennai",
        "2022-09-30",
        2950.0,
        "Operational",
        83.0,
    ),
    (
        "EQ-CHN-009",
        "Silent DG Set 250kVA",
        "Generator",
        "Kirloskar",
        "KG1-250WS",
        "Chennai",
        "2023-06-14",
        1340.0,
        "Operational",
        90.0,
    ),
    (
        "EQ-CHN-010",
        "Skid-Steer Loader S650",
        "Loader",
        "Bobcat",
        "S650",
        "Chennai",
        "2024-01-08",
        890.0,
        "Operational",
        86.0,
    ),
    # Coimbatore (10 units)
    (
        "EQ-CBE-001",
        "Crawler Excavator PC210",
        "Excavator",
        "Komatsu",
        "PC210-10M0",
        "Coimbatore",
        "2022-02-11",
        3180.0,
        "Operational",
        82.0,
    ),
    (
        "EQ-CBE-002",
        "Mobile Pick-n-Carry Crane 25T",
        "Crane",
        "ACE",
        "F250",
        "Coimbatore",
        "2021-10-19",
        4050.0,
        "Needs Attention",
        64.0,
    ),
    (
        "EQ-CBE-003",
        "Prime Power Generator 380kVA",
        "Generator",
        "Caterpillar",
        "CAT C13",
        "Coimbatore",
        "2022-12-03",
        2310.0,
        "Operational",
        85.0,
    ),
    (
        "EQ-CBE-004",
        "Heavy Bulldozer D85ESS",
        "Bulldozer",
        "Komatsu",
        "D85ESS-2",
        "Coimbatore",
        "2020-06-25",
        6120.0,
        "Under Maintenance",
        38.0,
    ),
    (
        "EQ-CBE-005",
        "Front-End Loader 950L",
        "Loader",
        "Caterpillar",
        "CAT 950L",
        "Coimbatore",
        "2023-02-14",
        1840.0,
        "Operational",
        80.0,
    ),
    (
        "EQ-CBE-006",
        "Self-Loading Concrete Mixer",
        "Concrete Mixer",
        "Ajax Fiori",
        "ARGO 4000",
        "Coimbatore",
        "2023-07-21",
        1410.0,
        "Operational",
        78.0,
    ),
    (
        "EQ-CBE-007",
        "Mini Excavator EC55D",
        "Excavator",
        "Volvo",
        "EC55D",
        "Coimbatore",
        "2024-03-01",
        720.0,
        "Operational",
        87.0,
    ),
    (
        "EQ-CBE-008",
        "Crawler Crane 100T",
        "Crane",
        "SANY",
        "SCC1000A",
        "Coimbatore",
        "2021-09-12",
        4420.0,
        "Operational",
        74.0,
    ),
    (
        "EQ-CBE-009",
        "Standby Generator 160kVA",
        "Generator",
        "Mahindra Powerol",
        "MP160",
        "Coimbatore",
        "2023-09-05",
        1120.0,
        "Operational",
        89.0,
    ),
    (
        "EQ-CBE-010",
        "Track Bulldozer SD16",
        "Bulldozer",
        "Shantui",
        "SD16",
        "Coimbatore",
        "2022-04-17",
        3690.0,
        "Needs Attention",
        59.0,
    ),
    # Bengaluru (10 units)
    (
        "EQ-BLR-001",
        "Hydraulic Excavator EX200",
        "Excavator",
        "Tata Hitachi",
        "EX200 Infra",
        "Bengaluru",
        "2021-11-28",
        4310.0,
        "Operational",
        81.0,
    ),
    (
        "EQ-BLR-002",
        "Flat-Top Tower Crane 12T",
        "Crane",
        "Potain",
        "MCT 205",
        "Bengaluru",
        "2022-01-16",
        3870.0,
        "Operational",
        85.0,
    ),
    (
        "EQ-BLR-003",
        "Acoustic DG Set 625kVA",
        "Generator",
        "Cummins",
        "C625D5",
        "Bengaluru",
        "2022-07-09",
        2890.0,
        "Needs Attention",
        67.0,
    ),
    (
        "EQ-BLR-004",
        "Ripper Bulldozer D65EX",
        "Bulldozer",
        "Komatsu",
        "D65EX-18",
        "Bengaluru",
        "2021-03-14",
        4950.0,
        "Operational",
        77.0,
    ),
    (
        "EQ-BLR-005",
        "Articulated Wheel Loader",
        "Loader",
        "JCB",
        "455ZX",
        "Bengaluru",
        "2023-05-11",
        1560.0,
        "Operational",
        84.0,
    ),
    (
        "EQ-BLR-006",
        "Batching & Transit Mixer 9m3",
        "Concrete Mixer",
        "Liebherr",
        "HTM 905",
        "Bengaluru",
        "2022-10-04",
        2480.0,
        "Under Maintenance",
        42.0,
    ),
    (
        "EQ-BLR-007",
        "Heavy Excavator SY365H",
        "Excavator",
        "SANY",
        "SY365H",
        "Bengaluru",
        "2023-08-19",
        1290.0,
        "Operational",
        86.0,
    ),
    (
        "EQ-BLR-008",
        "Rough-Terrain Crane 50T",
        "Crane",
        "Grove",
        "RT550E",
        "Bengaluru",
        "2021-12-07",
        3540.0,
        "Operational",
        75.0,
    ),
    (
        "EQ-BLR-009",
        "Backhoe Loader 3DX Super",
        "Loader",
        "JCB",
        "3DX Super",
        "Bengaluru",
        "2024-02-10",
        980.0,
        "Operational",
        91.0,
    ),
    (
        "EQ-BLR-010",
        "Mobile Concrete Mixer 6m3",
        "Concrete Mixer",
        "Schwing Stetter",
        "AM 6 FHC",
        "Bengaluru",
        "2023-11-22",
        1180.0,
        "Operational",
        80.0,
    ),
]


def seed_database(db: Session) -> None:
    """Seed initial demo users, 30 equipment records, telemetry, maintenance, and alerts."""
    if db.query(User).count() == 0:
        for u in DEMO_USERS:
            db.add(
                User(
                    email=u["email"],
                    full_name=u["full_name"],
                    role=u["role"],
                    hashed_password=hash_password(u["password"]),
                    is_active=True,
                )
            )
        db.commit()

    if db.query(Equipment).count() > 0:
        return

    rng = random.Random(42)
    today = date.today()
    now = datetime.now(UTC)
    equipment_list: list[Equipment] = []

    for row in SAMPLE_EQUIPMENT:
        code, name, cat, mfg, model, site, pdate_str, hours, status, util = row
        last_maint = today - timedelta(days=rng.randint(15, 110))
        next_maint = last_maint + timedelta(days=90)
        eq = Equipment(
            equipment_code=code,
            name=name,
            category=cat,
            manufacturer=mfg,
            model=model,
            site=site,
            purchase_date=date.fromisoformat(pdate_str),
            operating_hours=hours,
            status=status,
            health_score=92.0,
            utilization_pct=util,
            last_maintenance_date=last_maint,
            next_maintenance_date=next_maint,
        )
        db.add(eq)
        equipment_list.append(eq)

    db.flush()

    # Seed 8 historical telemetry readings per equipment unit
    for eq in equipment_list:
        latest_score = 92.0
        for step in range(8):
            ts = now - timedelta(hours=(7 - step) * 6)
            if eq.status == "Needs Attention" and step >= 6:
                temp = round(rng.uniform(97.0, 112.0), 1)
                vib = round(rng.uniform(7.5, 12.2), 2)
                fuel = round(rng.uniform(12.0, 26.0), 1)
            elif eq.status == "Under Maintenance":
                temp = round(rng.uniform(62.0, 78.0), 1)
                vib = round(rng.uniform(1.2, 3.5), 2)
                fuel = round(rng.uniform(40.0, 80.0), 1)
            else:
                temp = round(rng.uniform(74.0, 90.0), 1)
                vib = round(rng.uniform(2.0, 5.5), 2)
                fuel = round(rng.uniform(38.0, 94.0), 1)

            eval_res = evaluate_equipment_health(temp, vib, fuel, eq.operating_hours)
            latest_score = eval_res.health_score
            db.add(
                Telemetry(
                    equipment_id=eq.id,
                    recorded_at=ts,
                    engine_temp_c=temp,
                    vibration_mms=vib,
                    fuel_level_pct=fuel,
                    operating_hours=round(eq.operating_hours - (7 - step) * 2.5, 1),
                    health_score=eval_res.health_score,
                    evaluation_status=eval_res.evaluation_status,
                    evaluation_notes="; ".join(eval_res.warnings)
                    if eval_res.warnings
                    else "All parameters within normal thresholds.",
                    is_simulated=True,
                )
            )
        eq.health_score = latest_score

    # Seed realistic maintenance work orders (Completed, In Progress, Scheduled, Overdue)
    engineers = [
        "Karthik Subramanian",
        "Ramesh Babu",
        "Deepak Kulkarni",
        "Suresh Gowda",
    ]
    maintenance_seeds = [
        (
            0,
            "WO-2026-0001",
            "Preventive Service",
            "500-hour engine oil, hydraulic filter, and coolant flush.",
            "Completed",
            -14,
            -13,
            "Medium",
        ),
        (
            3,
            "WO-2026-0002",
            "Corrective Repair",
            "Inspect undercarriage track tension and hydraulic cooling fan.",
            "In Progress",
            -1,
            None,
            "Critical",
        ),
        (
            6,
            "WO-2026-0003",
            "Hydraulic Overhaul",
            "Replace main boom cylinder seals and pressure test.",
            "In Progress",
            -2,
            None,
            "High",
        ),
        (
            11,
            "WO-2026-0004",
            "Safety Inspection",
            "Load-moment indicator calibration and wire rope inspection.",
            "Scheduled",
            -4,
            None,
            "High",
        ),
        (
            13,
            "WO-2026-0005",
            "Engine Rebuild",
            "Turbocharger bearing replacement and injector calibration.",
            "In Progress",
            -3,
            None,
            "Critical",
        ),
        (
            19,
            "WO-2026-0006",
            "Preventive Service",
            "Transmission fluid change and radiator descaling.",
            "Scheduled",
            -2,
            None,
            "Medium",
        ),
        (
            22,
            "WO-2026-0007",
            "Electrical Diagnostics",
            "Alternator AVR check and fuel-water separator service.",
            "Scheduled",
            2,
            None,
            "High",
        ),
        (
            25,
            "WO-2026-0008",
            "Drum & Chute Service",
            "Concrete drum roller alignment and gearbox oil change.",
            "In Progress",
            0,
            None,
            "High",
        ),
        (
            1,
            "WO-2026-0009",
            "Preventive Service",
            "Slewing ring greasing and brake pad thickness check.",
            "Scheduled",
            5,
            None,
            "Medium",
        ),
        (
            14,
            "WO-2026-0010",
            "Preventive Service",
            "Bucket teeth replacement and axle oil inspection.",
            "Completed",
            -20,
            -19,
            "Low",
        ),
        (
            20,
            "WO-2026-0011",
            "Preventive Service",
            "Air filter replacement and hydraulic hose check.",
            "Scheduled",
            7,
            None,
            "Low",
        ),
        (
            27,
            "WO-2026-0012",
            "Safety Inspection",
            "Outrigger stabilizer valve check and boom NDT.",
            "Scheduled",
            10,
            None,
            "Medium",
        ),
    ]

    for eq_idx, code, mtype, desc, status, sched_offset, comp_offset, prio in maintenance_seeds:
        eq = equipment_list[eq_idx]
        db.add(
            Maintenance(
                work_order_code=code,
                equipment_id=eq.id,
                maintenance_type=mtype,
                description=desc,
                assigned_engineer=engineers[eq_idx % len(engineers)],
                priority=prio,
                scheduled_date=today + timedelta(days=sched_offset),
                status=status,
                completion_date=(today + timedelta(days=comp_offset))
                if comp_offset is not None
                else None,
            )
        )

    # Seed realistic alerts (Critical, Warning, Info)
    alert_seeds = [
        (
            3,
            "Critical",
            "Telemetry",
            "Critical Engine Temperature & Vibration (EQ-CHN-004)",
            "Engine temperature reached 111.2°C and vibration 11.8 mm/s during earthmoving shift.",
            "Active",
        ),
        (
            11,
            "Critical",
            "Telemetry",
            "Critical Vibration Threshold Exceeded (EQ-CBE-002)",
            "Boom hoist vibration at 11.4 mm/s (>= 11.0 mm/s critical limit).",
            "Active",
        ),
        (
            19,
            "Warning",
            "Telemetry",
            "Elevated Engine Temperature (EQ-CBE-010)",
            "Engine temperature at 101.4°C (>= 95.0°C warning limit).",
            "Active",
        ),
        (
            22,
            "Warning",
            "Telemetry",
            "Low Fuel & High Temperature (EQ-BLR-003)",
            "Fuel level dropped to 16.5% and coolant temp at 98.2°C.",
            "Active",
        ),
        (
            11,
            "Warning",
            "Maintenance",
            "Overdue Maintenance (WO-2026-0004)",
            "Safety Inspection scheduled 4 days ago is overdue.",
            "Active",
        ),
        (
            6,
            "Info",
            "Maintenance",
            "Equipment Moved to Maintenance Bay (EQ-CHN-007)",
            "Scheduled hydraulic overhaul started by Karthik Subramanian.",
            "Acknowledged",
        ),
        (
            0,
            "Info",
            "Telemetry",
            "Telemetry Baseline Verified (EQ-CHN-001)",
            "Post-service telemetry check passed all thresholds.",
            "Resolved",
        ),
    ]

    for eq_idx, sev, src, title, msg, status in alert_seeds:
        eq = equipment_list[eq_idx]
        db.add(
            Alert(
                equipment_id=eq.id,
                severity=sev,
                source=src,
                title=title,
                message=msg,
                status=status,
                acknowledged_by="manager@equippulse.demo"
                if status in ("Acknowledged", "Resolved")
                else None,
                acknowledged_at=now - timedelta(hours=5)
                if status in ("Acknowledged", "Resolved")
                else None,
                resolved_at=now - timedelta(hours=2) if status == "Resolved" else None,
            )
        )

    db.commit()
