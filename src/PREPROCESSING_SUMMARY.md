# Text Preprocessing Section - Added to Notebook

## Location
File: `notebooks/05_Advanced_Full_Dataset_Pipeline.ipynb`
Position: After data cleaning (Section 2), before feature preparation (Section 4)

## What Was Added

### Section 3: Text Preprocessing for Transaction Classification

#### 1. Markdown Explanation Cell
**Transaction-Specific Preprocessing Approach**

Explains why transaction classification is different from traditional NLP:

**What We PRESERVE:**
- Merchant names ("Starbucks", "Walmart", "Shell")
- Numbers (store IDs, transaction amounts, account numbers)
- Special characters (#, $, @, -, /)
- Acronyms and abbreviations ("ATM", "POS", "ACH")

**What We DO NOT Do (Traditional NLP):**
- Remove stop words ("the", "at", "to" can be informative)
- Stemming/Lemmatization ("shopping" vs "shop" are equivalent)
- Remove special characters (they indicate transaction types)
- Remove numbers (they help identify merchants/locations)

**Minimal Preprocessing Steps:**
1. Convert to lowercase (for consistency)
2. Remove excessive whitespace
3. Remove repeated characters ("hellooooo" -> "hello")
4. Keep everything else intact

#### 2. Code Cell: Preprocessing Function
```python
def preprocess_transaction(text):
    """
    Minimal preprocessing for transaction descriptions.
    Preserves merchant names, numbers, and special characters.
    """
    if pd.isna(text):
        return ""
    
    # Convert to lowercase
    text = str(text).lower()
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove repeated characters (more than 2 consecutive)
    text = re.sub(r'(.)\1{2,}', r'\1\1', text)
    
    # Trim whitespace
    text = text.strip()
    
    return text
```

Includes 8 test cases demonstrating:
- Preservation of merchant names and store numbers
- Preservation of special characters
- Preservation of transaction types (ATM, payment, subscription)
- Whitespace normalization
- Repeated character reduction

#### 3. Code Cell: Apply Preprocessing
- Applies `preprocess_transaction()` to entire dataset
- Creates new column: `processed_description`
- Checks for empty descriptions after preprocessing
- Shows before/after comparison for 15 sample transactions

#### 4. Code Cell: Impact Analysis
Analyzes what was preserved:
- Count of descriptions with numbers (before vs after)
- Count of descriptions with special characters (before vs after)
- Average description length change
- Most common merchant keywords (top 20 from 1000 samples)

Statistics tracked:
- Preservation rate for numbers
- Preservation rate for special characters
- Character length change percentage
- Word frequency distribution

#### 5. Markdown: Key Takeaways
Summary of preprocessing approach:
1. Minimal changes to preserve transaction features
2. Feature preservation (numbers, special chars, merchant names)
3. Consistency through lowercasing and whitespace normalization
4. Domain-specific approach for financial transactions

#### 6. Section Header Update
Changed "Feature Preparation" to "Section 4: Feature Preparation and Train-Test Split"

#### 7. Code Update: Use Preprocessed Data
Changed feature preparation to use preprocessed descriptions:
```python
# Before:
X = df['transaction_description']

# After:
X = df['processed_description']
```

## Key Differences from Traditional NLP

### Traditional NLP Preprocessing (NOT USED):
- Stop word removal
- Stemming (Porter, Snowball)
- Lemmatization (WordNet)
- Special character removal
- Number removal
- Punctuation stripping
- Part-of-speech tagging

### Transaction-Specific Preprocessing (USED):
- Lowercase conversion only
- Whitespace normalization only
- Repeated character reduction only
- Everything else preserved

## Why This Approach?

Transaction descriptions contain critical features that traditional NLP preprocessing would destroy:

**Example 1: Merchant Names**
- "STARBUCKS STORE #12345" -> "starbucks store #12345" (preserved)
- Traditional NLP would remove "#12345" losing store identification

**Example 2: Transaction Types**
- "ATM WITHDRAWAL" -> "atm withdrawal" (preserved)
- Traditional NLP might remove "ATM" as acronym or stopword

**Example 3: Special Characters**
- "Amazon.com*2X9Y3Z" -> "amazon.com*2x9y3z" (preserved)
- Traditional NLP would remove "*" losing transaction identifier

**Example 4: Numbers**
- "WALMART #2891 - GROCERY" -> "walmart #2891 - grocery" (preserved)
- Traditional NLP would remove numbers losing location context

## Code Cells Added
Total: 5 code cells, 3 markdown cells

## Notebook Structure After Addition

1. **Setup and Configuration**
2. **Data Loading and Cleaning**
3. **Text Preprocessing for Transaction Classification** (NEW)
   - Preprocessing function with examples
   - Apply to dataset
   - Impact analysis
4. **Feature Preparation and Train-Test Split** (updated to use processed_description)
5. **TF-IDF Vectorization**
6. **Model Training and Evaluation** (16 models)

## Files Modified
- `notebooks/05_Advanced_Full_Dataset_Pipeline.ipynb`

## New DataFrame Column
- `processed_description`: Minimally preprocessed transaction descriptions

## Dependencies Used
- `re` (regular expressions) - for pattern matching and replacement
- `pandas` - for data manipulation

## Expected Output When Run

1. **Preprocessing function examples**: 8 test cases showing transformations
2. **Dataset preprocessing**: Confirmation of preprocessing completion
3. **Before/After comparison**: 15 sample transactions
4. **Impact analysis statistics**:
   - Number preservation rate: ~100%
   - Special character preservation rate: ~100%
   - Average length change: minimal (< 5%)
   - Top 20 merchant keywords with frequencies

## Benefits

1. **Feature-Rich Data**: Preserves all meaningful transaction features
2. **Model Performance**: Maintains discriminative power of original text
3. **Domain Appropriate**: Tailored for financial transaction classification
4. **Educational Value**: Demonstrates when to deviate from standard NLP practices
5. **Reproducible**: Clear documentation of preprocessing choices
