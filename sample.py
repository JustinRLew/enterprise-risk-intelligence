"""Write fictional registers for a June 2026 risk committee exercise."""
import csv
from pathlib import Path

# ID, domain, risk, owner, likelihood, impact, KRI, unit, adverse direction, warning, breach, readings
DATA = [
    ("R01","Technology","Privileged access","Identity operations",2,2,"Overdue access reviews","%","up",4,8,[2,3,3,5,7,12]),
    ("R02","Operations","Payment exceptions","Payment operations",3,4,"Unresolved transfers per 10k","count","up",5,10,[4,6,8,9,12,11]),
    ("R03","Technology","Service availability","Platform engineering",2,4,"Monthly uptime","%","down",99.95,99.9,[99.99,99.98,99.96,99.94,99.97,99.98]),
    ("R04","Third party","Supplier assurance","Vendor oversight",2,3,"Reviews completed on time","%","down",95,85,[99,98,96,94,92,89]),
    ("R05","Operations","Customer complaints","Customer support",2,2,"Cases beyond target","%","up",6,10,[8,7,6,4,4,3]),
    ("R06","AI","Unverified AI responses","AI operations",3,3,"Unsupported answers","%","up",3,6,[2,2,3,4,5,7]),
    ("R07","Technology","Recovery readiness","Service continuity",4,4,"Successful recovery tests","%","down",98,90,[85,88,89,92,95,97]),
    ("R08","Third party","Vendor concentration","Procurement",3,4,"Spend with top supplier","%","up",45,60,[35,37,39,40,41,42]),
]
FINDINGS = [
    ("F101","R01","Missing sign-off on administrator reviews","High","2026-03-09","2026-04-30",""),
    ("F102","R01","Dormant privileged IDs still active","High","2026-05-04","2026-06-15",""),
    ("F103","R01","Incomplete service account inventory","Medium","2026-06-10","2026-07-10",""),
    ("F201","R02","Settlement reconciliation backlog","High","2026-04-11","2026-06-12",""),
    ("F301","R03","Outage notification delay","Low","2026-02-15","2026-03-01","2026-02-28"),
    ("F401","R04","Vendor evidence incomplete","Medium","2026-04-17","2026-07-12",""),
    ("F501","R05","Manual queue error","Low","2026-01-05","2026-02-14","2026-02-02"),
    ("F601","R06","Missing source checks on draft answers","High","2026-05-02","2026-07-01",""),
    ("F701","R07","Backup validation procedure outdated","High","2026-01-14","2026-05-15","2026-06-21"),
    ("F702","R07","Incomplete restore exercise","Medium","2026-04-12","2026-06-30",""),
]


def write(folder):
    folder = Path(folder)
    folder.mkdir(exist_ok=True)
    def save(name, fields, rows):
        with (folder / (name + ".csv")).open("w", newline="", encoding="utf8") as stream:
            writer = csv.writer(stream)
            writer.writerow(fields.split())
            writer.writerows(rows)
    save("assessments", "id domain risk owner likelihood impact indicator unit adverse warning breach",
         [r[:-1] for r in DATA])
    save("readings", "risk_id month value",
         [(r[0], f"2026-{m:02}", v) for r in DATA for m, v in enumerate(r[-1], 1)])
    save("findings", "id risk_id title severity opened due closed", FINDINGS)


if __name__ == "__main__":
    write("sample")
