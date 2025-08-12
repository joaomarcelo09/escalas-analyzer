import pandas as pd
import re
from collections import defaultdict

def normalize_name(name):
    return re.sub(r'\s+', ' ', name.strip().lower())

# === EXCEPTIONS E ASSIGNMENTS ===
exceptions = """
Adriano
Data: 20/08/2025 noite

Bani
Data: 24/08/2025 dia

Claudomiro
Data: 31/08/2025 dia
"""

assignments = """
Adriano - PP2
Data: 13/08/2025 noite

Adriano Verdan - PL
Data: 03/08/2025 dia

Alexandro - P5
Data: 17/08/2025 noite
"""

raw_data = """
Data  
AGOST 03 DM
Fabiano	PP2
Sandro	PP
Adriano	PL
Valdinei	PE
Rogério	EST1
J. Eduardo	GA1
Valério	P1
Geraldo	P2
Severino	P3
Maurício	P4
Alexandro	P5
Adriano Verdan	P6
AGOST 03 DN
Nixon	PP2
Hernanes	PP
Claúdio	PL
Marcos	PE
Edson	EST1
Roberto	GA1
Bani	P1
Jorge	P2
Claudomiro	P3
Marcelo	P4
Samuel	P5
Jaime	P6
AGOST 06 QUA
Jeferson	PP2
Jorge	PP
Jaime	PL
Roberto	PE
Marcelo	EST1
Hernanes	GA1
Claúdio	P1
Sandro	P2
Nixon	P3
Edson	P4
Marcos	P5
Valdinei	P6
AGOST 10 DM
Maurício	PP2
Claudomiro	PP
J. Eduardo	PL
Bani	PE
Samuel	EST1
Fabiano	GA1
Jeferson	P1
Rogério	P2
Adriano	P3
Adriano Verdan	P4
Alexandro	P5
Geraldo	P6
AGOST 10 DN
Valério	PP2
Severino	PP
Valdinei	PL
Claúdio	PE
Edson	EST1
Sandro	GA1
Dc. Silvio	P1
Jaime	P2
Hernanes	P3
Nixon	P4
Jorge	P5
Marcos	P6
AGOST 13 QUA
Geraldo	PP2
Alexandro	PP
Adriano Verdan	PL
Rogério	PE
Samuel	EST1
Roberto	GA1
Bani	P1
Maurício	P2
Adriano	P3
J. Eduardo	P4
Severino	P5
Marcelo	P6
AGOST 17 DM
Fabiano	PP2
Jeferson	PP
Claudomiro	PL
Valério	PE
Hernanes	EST1
Rogério	GA1
Edson	P1
Valdinei	P2
Claúdio	P3
Samuel	P4
Roberto	P5
Adriano Verdan	P6
AGOST 17 DN
Maurício	PP2
Adriano	PP
Marcos	PL
Bani	PE
J. Eduardo	EST1
Nixon	GA1
Marcelo	P1
Jaime	P2
Jorge	P3
Geraldo	P4
Sandro	P5
Alexandro	P6
AGOST 20 QUA
Severino	PP2
Jeferson	PP
Fabiano	PL
Claudomiro	PE
Valério	EST1
Edson	GA1
Dc. Enivando	P1
Adriano	P2
Bani	P3
Claúdio	P4
Valdinei	P5
Samuel	P6
AGOST 24 DM
Jorge	PP2
Roberto	PP
Nixon	PL
Sandro	PE
Marcelo	EST1
Fabiano	GA1
Valério	P1
Claudomiro	P2
Jeferson	P3
Rogério	P4
Severino	P5
J. Eduardo	P6
AGOST 24 DN
Jaime	PP2
Adriano Verdan	PP
Geraldo	PL
Alexandro	PE
Hernanes	EST1
Marcos	GA1
Maurício	P1
Dc. Thiago	P2
Samuel	P3
Bani	P4
Claúdio	P5
Edson	P6
AGOST 27 QUA
Adriano Verdan	PP2
Sandro	PP
Marcelo	PL
Rogério	PE
Marcos	EST1
Claudomiro	GA1
Fabiano	P1
Jeferson	P2
Valério	P3
Hernanes	P4
J. Eduardo	P5
Alexandro	P6
AGOST 31 DM
Severino	PP2
Maurício	PP
Roberto	PL
Nixon	PE
Geraldo	EST1
Adriano	GA1
Jaime	P1
Jorge	P2
Valdinei	P3
Marcelo	P4
Valério	P5
Jeferson	P6
AGOST 31 DN
Samuel	PP2
Alexandro	PP
Edson	PL
Claúdio	PE
Bani	EST1
Fabiano	GA1
Marcos	P1
Adriano Verdan	P2
Rogério	P3
Claudomiro	P4
Sandro	P5
Hernanes	P6
"""

# === SETORES
in_sectors = ["GA1", "P3", "P4", "P5", "P6", "P1", "P2"]
out_sectors = ["PP2", "PL", "EST1", "PE", "PP"]

# === PARSE DO RAW_DATA
lines = raw_data.strip().splitlines()
entries = []
current_date = ""
turno = ""
entry_count = defaultdict(int)

for line in lines:
    if re.match(r'[A-Z]{4} \d{2}', line):
        current_date = line.strip()
        entry_count[current_date] += 1
        turno = "dia" if entry_count[current_date] == 1 else "noite"
    elif '\t' in line:
        name, role = line.split('\t')
        role = role.strip()
        if role in out_sectors:
            position_type = "OUT"
        elif role in in_sectors:
            position_type = "IN"
        else:
            position_type = "UNKNOWN"
        # Formata data
        match = re.match(r'([A-Z]{4}) (\d{2})', current_date)
        if match:
            month_str, day = match.groups()
            month_map = {
                "JULH": "07", "AGOST": "08", "SET": "09", "OUT": "10",
                "NOV": "11", "DEZ": "12"
            }
            month = month_map.get(month_str, "00")
            formatted_date = f"{day}/" + month + "/2025"
        else:
            formatted_date = "00/00/0000"
        entries.append((formatted_date, name.strip(), role, position_type, turno))

# DataFrame principal
df = pd.DataFrame(entries, columns=["Date", "Name", "Role", "Position", "Shift"])
df["NormalizedName"] = df["Name"].apply(normalize_name)

# === CONTAGEM TOTAL ESCALAS
total_scaled = df['Name'].value_counts().reset_index()
total_scaled.columns = ['Name', 'TotalScaled']

# === CONTAGEM IN e OUT
position_counts = df.pivot_table(index="Name", columns="Position", aggfunc="size", fill_value=0).reset_index()

# === JUNTA OS DADOS
final_df = pd.merge(total_scaled, position_counts, on="Name", how="left")

# Se não tiver IN ou OUT, adiciona coluna com zero
if "IN" not in final_df.columns:
    final_df["IN"] = 0
if "OUT" not in final_df.columns:
    final_df["OUT"] = 0

# Organiza
final_df = final_df.sort_values(by="TotalScaled", ascending=False).reset_index(drop=True)
# Mostra resultado final
print(final_df)
