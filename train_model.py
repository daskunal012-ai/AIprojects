"""
Model Training Module for Fake News Detection
Trains Logistic Regression and Naive Bayes models
Includes model evaluation and visualization
"""

import os
import pickle
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import (
    accuracy_score, 
    confusion_matrix, 
    classification_report,
    roc_auc_score,
    roc_curve
)
from preprocess import load_and_preprocess_data, split_data


class FakeNewsModelTrainer:
    """
    Trainer for fake news detection models
    Handles TF-IDF vectorization, model training, and evaluation
    """
    
    def __init__(self, max_features=5000):
        """
        Initialize trainer
        
        Args:
            max_features (int): Maximum features for TF-IDF vectorizer
        """
        self.max_features = max_features
        self.vectorizer = None
        self.models = {}
        self.results = {}
    
    def create_vectorizer(self):
        """
        Create TF-IDF vectorizer
        
        Returns:
            TfidfVectorizer: Configured vectorizer
        """
        self.vectorizer = TfidfVectorizer(
            max_features=self.max_features,
            min_df=5,
            max_df=0.8,
            stop_words='english',
            ngram_range=(1, 2),
            sublinear_tf=True
        )
        return self.vectorizer
    
    def fit_vectorizer(self, X_train):
        """
        Fit vectorizer on training data
        
        Args:
            X_train: Training text data
            
        Returns:
            sparse matrix: Transformed training data
        """
        print("Fitting TF-IDF vectorizer...")
        X_train_vec = self.vectorizer.fit_transform(X_train)
        print(f"Vectorizer fitted. Shape: {X_train_vec.shape}")
        return X_train_vec
    
    def transform_data(self, X):
        """
        Transform text data using fitted vectorizer
        
        Args:
            X: Text data to transform
            
        Returns:
            sparse matrix: Transformed data
        """
        return self.vectorizer.transform(X)
    
    def train_logistic_regression(self, X_train_vec, y_train):
        """
        Train Logistic Regression model
        
        Args:
            X_train_vec: Vectorized training features
            y_train: Training labels
            
        Returns:
            LogisticRegression: Trained model
        """
        print("\nTraining Logistic Regression...")
        model = LogisticRegression(
            max_iter=1000,
            solver='lbfgs',
            random_state=42,
            C=10,
            class_weight='balanced'
        )
        model.fit(X_train_vec, y_train)
        print("Logistic Regression training completed!")
        
        self.models['Logistic Regression'] = model
        return model
    
    def train_naive_bayes(self, X_train_vec, y_train):
        """
        Train Multinomial Naive Bayes model
        
        Args:
            X_train_vec: Vectorized training features
            y_train: Training labels
            
        Returns:
            MultinomialNB: Trained model
        """
        print("\nTraining Multinomial Naive Bayes...")
        model = MultinomialNB(alpha=0.1)
        model.fit(X_train_vec, y_train)
        print("Naive Bayes training completed!")
        
        self.models['Naive Bayes'] = model
        return model
    
    def evaluate_model(self, model, X_test_vec, y_test, model_name):
        """
        Evaluate model performance
        
        Args:
            model: Trained model
            X_test_vec: Vectorized test features
            y_test: Test labels
            model_name (str): Name of model for reporting
            
        Returns:
            dict: Performance metrics
        """
        print(f"\n{'='*50}")
        print(f"Evaluating {model_name}")
        print(f"{'='*50}")
        
        # Predictions
        y_pred = model.predict(X_test_vec)
        y_pred_proba = model.predict_proba(X_test_vec)[:, 1]
        
        # Metrics
        accuracy = accuracy_score(y_test, y_pred)
        auc_score = roc_auc_score(y_test, y_pred_proba)
        conf_matrix = confusion_matrix(y_test, y_pred)
        class_report = classification_report(
            y_test, y_pred, 
            target_names=['Fake', 'Real'],
            zero_division=0
        )
        
        # Print results
        print(f"\nAccuracy: {accuracy:.4f}")
        print(f"AUC Score: {auc_score:.4f}")
        print(f"\nConfusion Matrix:\n{conf_matrix}")
        print(f"\nClassification Report:\n{class_report}")
        
        # Store results
        results = {
            'accuracy': accuracy,
            'auc_score': auc_score,
            'confusion_matrix': conf_matrix,
            'classification_report': class_report,
            'y_pred': y_pred,
            'y_pred_proba': y_pred_proba
        }
        
        self.results[model_name] = results
        return results
    
    def visualize_results(self, y_test, output_dir='outputs'):
        """
        Create visualizations for model results
        
        Args:
            y_test: Test labels
            output_dir (str): Directory to save plots
        """
        os.makedirs(output_dir, exist_ok=True)
        
        # Set style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (15, 10)
        
        # Create subplots
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Fake News Detection - Model Performance', fontsize=16, fontweight='bold')
        
        # 1. Confusion Matrix Comparison
        ax = axes[0, 0]
        model_names = list(self.results.keys())
        
        for idx, model_name in enumerate(model_names):
            cm = self.results[model_name]['confusion_matrix']
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax, alpha=0.5)
        
        ax.set_title('Confusion Matrix - Logistic Regression vs Naive Bayes', fontweight='bold')
        ax.set_xlabel('Predicted')
        ax.set_ylabel('Actual')
        
        # 2. Accuracy Comparison
        ax = axes[0, 1]
        accuracies = [self.results[name]['accuracy'] for name in model_names]
        colors = ['#2ecc71', '#3498db']
        bars = ax.bar(model_names, accuracies, color=colors, alpha=0.7, edgecolor='black', linewidth=1.5)
        ax.set_ylabel('Accuracy', fontweight='bold')
        ax.set_title('Model Accuracy Comparison', fontweight='bold')
        ax.set_ylim([0, 1])
        
        # Add value labels on bars
        for bar, acc in zip(bars, accuracies):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{acc:.4f}',
                    ha='center', va='bottom', fontweight='bold')
        
        # 3. AUC Score Comparison
        ax = axes[1, 0]
        auc_scores = [self.results[name]['auc_score'] for name in model_names]
        bars = ax.bar(model_names, auc_scores, color=colors, alpha=0.7, edgecolor='black', linewidth=1.5)
        ax.set_ylabel('AUC Score', fontweight='bold')
        ax.set_title('AUC Score Comparison', fontweight='bold')
        ax.set_ylim([0, 1])
        
        # Add value labels on bars
        for bar, auc in zip(bars, auc_scores):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{auc:.4f}',
                    ha='center', va='bottom', fontweight='bold')
        
        # 4. ROC Curves
        ax = axes[1, 1]
        colors_roc = ['#e74c3c', '#9b59b6']
        
        for idx, (model_name, color) in enumerate(zip(model_names, colors_roc)):
            y_pred_proba = self.results[model_name]['y_pred_proba']
            fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
            auc = self.results[model_name]['auc_score']
            ax.plot(fpr, tpr, label=f'{model_name} (AUC={auc:.4f})', 
                   linewidth=2.5, color=color)
        
        ax.plot([0, 1], [0, 1], 'k--', linewidth=1, label='Random Classifier')
        ax.set_xlabel('False Positive Rate', fontweight='bold')
        ax.set_ylabel('True Positive Rate', fontweight='bold')
        ax.set_title('ROC Curve Comparison', fontweight='bold')
        ax.legend(loc='lower right', fontsize=10)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f'{output_dir}/model_comparison.png', dpi=300, bbox_inches='tight')
        print(f"\nVisualization saved to {output_dir}/model_comparison.png")
        plt.close()
    
    def save_models(self, model_dir='model'):
        """
        Save trained models and vectorizer to disk
        
        Args:
            model_dir (str): Directory to save models
        """
        os.makedirs(model_dir, exist_ok=True)
        
        # Save vectorizer
        vectorizer_path = os.path.join(model_dir, 'vectorizer.pkl')
        with open(vectorizer_path, 'wb') as f:
            pickle.dump(self.vectorizer, f)
        print(f"Vectorizer saved to {vectorizer_path}")
        
        # Save best model (Logistic Regression usually performs better)
        if 'Logistic Regression' in self.models:
            model_path = os.path.join(model_dir, 'model.pkl')
            with open(model_path, 'wb') as f:
                pickle.dump(self.models['Logistic Regression'], f)
            print(f"Best model (Logistic Regression) saved to {model_path}")
        
        # Also save Naive Bayes for comparison
        if 'Naive Bayes' in self.models:
            nb_path = os.path.join(model_dir, 'model_nb.pkl')
            with open(nb_path, 'wb') as f:
                pickle.dump(self.models['Naive Bayes'], f)
            print(f"Naive Bayes model saved to {nb_path}")


def main():
    """
    Main training pipeline
    """
    print("=" * 60)
    print("FAKE NEWS DETECTION - MODEL TRAINING PIPELINE")
    print("=" * 60)
    
    # Step 1: Load and preprocess data
    print("\n[STEP 1] Loading and Preprocessing Data")
    print("-" * 60)
    
    # Check if dataset exists
    dataset_path = 'dataset/fake_news.csv'
    if not os.path.exists(dataset_path):
        print(f"\n⚠️  Dataset not found at {dataset_path}")
        print("Please download the Fake News dataset from Kaggle:")
        print("https://www.kaggle.com/datasets/clmentbisaillon/fake-and-real-news-dataset")
        print("\nPlace the CSV file in the 'dataset' folder with name 'fake_news.csv'")
        print("\nExpected columns: 'title', 'text', 'label'")
        print("Label: 0 = Fake News, 1 = Real News")
        return
    
    df = load_and_preprocess_data(dataset_path)
    
    # Step 2: Split data
    print("\n[STEP 2] Splitting Data")
    print("-" * 60)
    
    X = df['cleaned_text']
    y = df['label']
    
    X_train, X_test, y_train, y_test = split_data(X, y)
    
    # Step 3: Create and fit vectorizer
    print("\n[STEP 3] Feature Extraction (TF-IDF)")
    print("-" * 60)
    
    trainer = FakeNewsModelTrainer(max_features=5000)
    trainer.create_vectorizer()
    X_train_vec = trainer.fit_vectorizer(X_train)
    X_test_vec = trainer.transform_data(X_test)
    
    # Step 4: Train models
    print("\n[STEP 4] Training Models")
    print("-" * 60)
    
    trainer.train_logistic_regression(X_train_vec, y_train)
    trainer.train_naive_bayes(X_train_vec, y_train)
    
    # Step 5: Evaluate models
    print("\n[STEP 5] Evaluating Models")
    print("-" * 60)
    
    trainer.evaluate_model(
        trainer.models['Logistic Regression'], 
        X_test_vec, y_test, 
        'Logistic Regression'
    )
    trainer.evaluate_model(
        trainer.models['Naive Bayes'], 
        X_test_vec, y_test, 
        'Naive Bayes'
    )
    
    # Step 6: Visualize results
    print("\n[STEP 6] Creating Visualizations")
    print("-" * 60)
    
    trainer.visualize_results(y_test)
    
    # Step 7: Save models
    print("\n[STEP 7] Saving Models")
    print("-" * 60)
    
    trainer.save_models()
    
    print("\n" + "=" * 60)
    print("✅ TRAINING COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print("\nModels saved in 'model' directory:")
    print("  - model.pkl (Logistic Regression)")
    print("  - model_nb.pkl (Naive Bayes)")
    print("  - vectorizer.pkl (TF-IDF Vectorizer)")
    print("\nYou can now run: python app.py")


if __name__ == "__main__":
    main()
