#!/bin/bash
# DataForge Demo Script
# Downloads real dataset, injects quality issues, and runs analysis

set -e  # Exit on error

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   DataForge Demo - Quality Analysis    ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════╝${NC}"
echo ""

# Check dependencies
echo -e "${YELLOW}Checking dependencies...${NC}"
if ! command -v python &> /dev/null; then
    echo -e "${RED}✗ Python not found. Please install Python 3.9+${NC}"
    exit 1
fi

if ! command -v curl &> /dev/null; then
    echo -e "${RED}✗ curl not found. Please install curl${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Dependencies found${NC}"
echo ""

# Create demo directory
DEMO_DIR="demo_data"
mkdir -p "$DEMO_DIR"
cd "$DEMO_DIR"

# Download Titanic dataset (a known dataset with quality issues)
echo -e "${YELLOW}Downloading sample dataset (Titanic)...${NC}"
DATASET_URL="https://raw.githubusercontent.com/mwaskom/seaborn-data/master/titanic.csv"
ORIGINAL_FILE="titanic_original.csv"

if [ ! -f "$ORIGINAL_FILE" ]; then
    curl -s -o "$ORIGINAL_FILE" "$DATASET_URL"
    echo -e "${GREEN}✓ Downloaded${NC}"
else
    echo -e "${GREEN}✓ Using cached dataset${NC}"
fi

echo ""
echo -e "${YELLOW}Injecting quality issues...${NC}"

# Create Python script to inject issues
python3 << 'EOF'
import pandas as pd
import numpy as np

# Read original dataset
df = pd.read_csv('titanic_original.csv')

# Store original shape for reporting
original_rows = len(df)

print(f"  Original dataset: {original_rows} rows, {len(df.columns)} columns")

# Issue 1: Inject 15% missing values randomly
print("  • Injecting 15% missing values...")
missing_percentage = 0.15
num_missing = int(len(df) * missing_percentage)
for _ in range(num_missing):
    row_idx = np.random.randint(0, len(df))
    col_idx = np.random.randint(0, len(df.columns))
    df.iloc[row_idx, col_idx] = np.nan

# Issue 2: Inject 5% duplicate rows
print("  • Injecting 5% duplicate rows...")
num_duplicates = int(len(df) * 0.05)
duplicate_rows = df.sample(n=num_duplicates).reset_index(drop=True)
df = pd.concat([df, duplicate_rows], ignore_index=True)

# Issue 3: Create severe class imbalance in 'sex' column if it exists
if 'sex' in df.columns:
    print("  • Creating gender imbalance (heavily male-biased)...")
    male_indices = df[df['sex'] == 'male'].index
    female_indices = df[df['sex'] == 'female'].index
    
    # Remove 70% of female records for imbalance
    to_remove = np.random.choice(female_indices, size=int(len(female_indices) * 0.7), replace=False)
    df = df.drop(to_remove).reset_index(drop=True)

# Issue 4: Inconsistent formatting in categorical columns
if 'embark_town' in df.columns:
    print("  • Injecting format inconsistencies...")
    df.loc[df['embark_town'] == 'Cherbourg', 'embark_town'] = 'Cherbourg'
    df.loc[df['embark_town'] == 'Southampton', 'embark_town'] = 'southampton'  # Mixed case
    df.loc[df['embark_town'] == 'Queenstown', 'embark_town'] = 'QT'  # Abbreviation

# Issue 5: Outliers in numeric columns
if 'fare' in df.columns:
    print("  • Injecting outliers in fare column...")
    outlier_indices = np.random.choice(df.index, size=int(len(df) * 0.02), replace=False)
    df.loc[outlier_indices, 'fare'] = np.random.uniform(500, 10000, size=len(outlier_indices))

# Save modified dataset
output_file = 'titanic_dirty.csv'
df.to_csv(output_file, index=False)

print(f"\n  Dirty dataset: {len(df)} rows, {len(df.columns)} columns")
print(f"  → {len(df) - original_rows} duplicate rows added")
print(f"  → ~{int(original_rows * 0.15)} cells set to missing")
print(f"  → Severe class imbalance in gender column")
print(f"  → Format inconsistencies in categorical data")
print(f"  → Outliers in numeric columns")
print(f"\n✓ Saved to: {output_file}")
EOF

echo -e "${GREEN}✓ Quality issues injected${NC}"
echo ""

# Show dataset comparison
echo -e "${YELLOW}Dataset Summary:${NC}"
python3 << 'EOF'
import pandas as pd

print("\nDirty Dataset Profile:")
df = pd.read_csv('titanic_dirty.csv')
print(f"  Shape: {df.shape}")
print(f"  Missing values: {df.isna().sum().sum()} ({df.isna().sum().sum() / df.size * 100:.1f}%)")
print(f"  Duplicate rows: {df.duplicated().sum()}")
print(f"\n  Data types:")
for dtype in df.dtypes.unique():
    print(f"    • {dtype}: {(df.dtypes == dtype).sum()} columns")
EOF

echo ""
echo -e "${YELLOW}Running DataForge Analysis...${NC}"
echo ""

# Check if CLI is installed, if not try direct module execution
if command -v dataforge &> /dev/null; then
    echo "Using installed CLI: dataforge"
    dataforge analyze titanic_dirty.csv --output text
else
    echo -e "${YELLOW}Note: Installing CLI from setup.py${NC}"
    cd ..
    pip install -e cli/ > /dev/null 2>&1
    cd demo_data
    dataforge analyze titanic_dirty.csv --output text
fi

echo ""
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo -e "${GREEN}✓ Demo Analysis Complete!${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo ""

# Save JSON report for further inspection
dataforge analyze titanic_dirty.csv --output json --save titanic_report.json 2>/dev/null || echo ""

echo -e "${YELLOW}Next Steps:${NC}"
echo "  1. Open web dashboard: http://localhost:5173"
echo "  2. Upload your own CSV file"
echo "  3. Generate more detailed reports"
echo "  4. Check JSON report: $(pwd)/titanic_report.json"
echo ""
echo -e "${YELLOW}Run from project root:${NC}"
echo "  make docker      # Start full stack"
echo "  make demo        # Run this demo again"
echo ""
