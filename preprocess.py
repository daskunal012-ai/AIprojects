"""
Data Preprocessing Module for Fake News Detection
Handles NLP preprocessing including tokenization, stopword removal, stemming, etc.
"""

import re
import string
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from nltk.tokenize import word_tokenize
import pandas as pd
import numpy as np

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')


class TextPreprocessor:
    """
    Comprehensive text preprocessing for NLP tasks
    Includes cleaning, tokenization, stopword removal, and stemming
    """
    
    def __init__(self):
        """Initialize preprocessor with NLTK tools"""
        self.stemmer = PorterStemmer()
        self.stop_words = set(stopwords.words('english'))
    
    def remove_urls(self, text):
        """Remove URLs from text"""
        url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        return re.sub(url_pattern, '', text)
    
    def remove_emails(self, text):
        """Remove email addresses from text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        return re.sub(email_pattern, '', text)
    
    def remove_html_tags(self, text):
        """Remove HTML tags from text"""
        html_pattern = r'<.*?>'
        return re.sub(html_pattern, '', text)
    
    def remove_special_characters(self, text):
        """Remove special characters and digits, keep only alphabets and spaces"""
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        return text
    
    def remove_extra_whitespace(self, text):
        """Remove extra whitespaces"""
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def convert_to_lowercase(self, text):
        """Convert text to lowercase"""
        return text.lower()
    
    def tokenize(self, text):
        """Tokenize text into words"""
        return word_tokenize(text)
    
    def remove_stopwords(self, tokens):
        """Remove stopwords from token list"""
        return [word for word in tokens if word not in self.stop_words]
    
    def stemming(self, tokens):
        """Apply stemming to tokens"""
        return [self.stemmer.stem(word) for word in tokens]
    
    def clean_text(self, text):
        """
        Complete preprocessing pipeline
        Combines all cleaning steps
        
        Args:
            text (str): Raw text to clean
            
        Returns:
            str: Cleaned and processed text
        """
        if not isinstance(text, str):
            return ""
        
        # Step 1: Remove URLs and emails
        text = self.remove_urls(text)
        text = self.remove_emails(text)
        text = self.remove_html_tags(text)
        
        # Step 2: Convert to lowercase
        text = self.convert_to_lowercase(text)
        
        # Step 3: Remove special characters and extra spaces
        text = self.remove_special_characters(text)
        text = self.remove_extra_whitespace(text)
        
        # Step 4: Tokenize
        tokens = self.tokenize(text)
        
        # Step 5: Remove stopwords
        tokens = self.remove_stopwords(tokens)
        
        # Step 6: Stemming
        tokens = self.stemming(tokens)
        
        # Return as string
        return ' '.join(tokens)
    
    def preprocess_dataframe(self, df, text_columns):
        """
        Preprocess multiple columns in a dataframe
        
        Args:
            df (DataFrame): Input dataframe
            text_columns (list): List of column names to preprocess
            
        Returns:
            DataFrame: Dataframe with cleaned text columns
        """
        df_copy = df.copy()
        
        for col in text_columns:
            if col in df_copy.columns:
                # Handle missing values
                df_copy[col] = df_copy[col].fillna('')
                # Apply cleaning
                df_copy[col] = df_copy[col].apply(self.clean_text)
        
        return df_copy
    
    def combine_text(self, df, columns, output_column='combined_text'):
        """
        Combine multiple text columns into one
        
        Args:
            df (DataFrame): Input dataframe
            columns (list): Columns to combine
            output_column (str): Name of output column
            
        Returns:
            DataFrame: Dataframe with combined text column
        """
        df_copy = df.copy()
        df_copy[output_column] = ''
        
        for col in columns:
            if col in df_copy.columns:
                df_copy[output_column] += ' ' + df_copy[col].fillna('')
        
        # Clean the combined text
        df_copy[output_column] = df_copy[output_column].apply(self.clean_text)
        
        return df_copy


def load_and_preprocess_data(file_path, text_columns=['title', 'text']):
    """
    Load CSV file and preprocess data
    
    Args:
        file_path (str): Path to CSV file
        text_columns (list): Columns containing text to preprocess
        
    Returns:
        DataFrame: Preprocessed dataframe
    """
    print(f"Loading data from {file_path}...")
    df = pd.read_csv(file_path)
    
    print(f"Data shape: {df.shape}")
    print(f"Missing values:\n{df.isnull().sum()}")
    
    # Remove rows with missing values in important columns
    df = df.dropna(subset=['label'] + [col for col in text_columns if col in df.columns])
    print(f"Data shape after removing NaN: {df.shape}")
    
    # Initialize preprocessor
    preprocessor = TextPreprocessor()
    
    # Preprocess text columns
    print("Preprocessing text columns...")
    df = preprocessor.preprocess_dataframe(df, text_columns)
    
    # Combine title and text into single column
    print("Combining text columns...")
    df = preprocessor.combine_text(df, text_columns, output_column='cleaned_text')
    
    # Remove rows with empty text
    df = df[df['cleaned_text'].str.strip() != '']
    
    print(f"Final data shape: {df.shape}")
    print(f"\nSample of cleaned text:\n{df['cleaned_text'].iloc[0][:200]}...")
    
    return df


def split_data(X, y, test_size=0.2, random_state=42):
    """
    Split data into training and testing sets
    
    Args:
        X: Features
        y: Labels
        test_size (float): Proportion of test set
        random_state (int): Random seed
        
    Returns:
        tuple: (X_train, X_test, y_train, y_test)
    """
    from sklearn.model_selection import train_test_split
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )
    
    print(f"Training set size: {X_train.shape}")
    print(f"Testing set size: {X_test.shape}")
    print(f"Training set label distribution:\n{pd.Series(y_train).value_counts()}")
    print(f"Testing set label distribution:\n{pd.Series(y_test).value_counts()}")
    
    return X_train, X_test, y_train, y_test


if __name__ == "__main__":
    # Test preprocessing
    preprocessor = TextPreprocessor()
    
    test_text = """
    Check out this fake news about COVID-19! Visit http://example.com for more info.
    Contact us at fake@news.com. This is COMPLETELY TRUE and verified!!!
    """
    
    cleaned = preprocessor.clean_text(test_text)
    print("Original text:")
    print(test_text)
    print("\nCleaned text:")
    print(cleaned)
