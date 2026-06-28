"""
Machine Learning Model Training Module
Builds and trains CNN for weather classification using transfer learning
"""

import tensorflow as tf
from tensorflow.keras.applications import MobileNetV2, ResNet50, EfficientNetB0
from tensorflow.keras.models import Sequential, Model, load_model
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout, Input
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau, TensorBoard
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import numpy as np
import logging
from pathlib import Path
from datetime import datetime
import json
import sys
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config.config import MODEL_CONFIG, AUGMENTATION_CONFIG, WEATHER_CATEGORIES, DATA_DIR, MODELS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WeatherModel:
    """Weather classification model using transfer learning"""
    
    def __init__(self, model_name: str = None):
        """
        Initialize the model
        
        Args:
            model_name: Name of pre-trained model ('MobileNetV2', 'ResNet50', 'EfficientNetB0')
        """
        self.model_name = model_name or MODEL_CONFIG['base_model']
        self.input_shape = MODEL_CONFIG['input_shape']
        self.num_classes = len(WEATHER_CATEGORIES)
        self.learning_rate = MODEL_CONFIG['learning_rate']
        self.model = None
        
    def build_model(self) -> Model:
        """
        Build the CNN model with transfer learning
        
        Returns:
            Compiled Keras model
        """
        logger.info(f"Building model with {self.model_name}")
        
        # Load pre-trained base model
        if self.model_name == 'MobileNetV2':
            base_model = MobileNetV2(
                input_shape=self.input_shape,
                include_top=False,
                weights='imagenet'
            )
        elif self.model_name == 'ResNet50':
            base_model = ResNet50(
                input_shape=self.input_shape,
                include_top=False,
                weights='imagenet'
            )
        elif self.model_name == 'EfficientNetB0':
            base_model = EfficientNetB0(
                input_shape=self.input_shape,
                include_top=False,
                weights='imagenet'
            )
        else:
            raise ValueError(f"Unknown model: {self.model_name}")
        
        # Freeze base model layers
        base_model.trainable = False
        
        # Build complete model
        model = Sequential([
            base_model,
            GlobalAveragePooling2D(),
            Dense(256, activation='relu'),
            Dropout(MODEL_CONFIG['dropout_rate']),
            Dense(128, activation='relu'),
            Dropout(MODEL_CONFIG['dropout_rate'] * 0.5),
            Dense(self.num_classes, activation='softmax')
        ])
        
        # Compile model
        model.compile(
            optimizer=Adam(learning_rate=self.learning_rate),
            loss='categorical_crossentropy',
            metrics=['accuracy', tf.keras.metrics.Precision(), tf.keras.metrics.Recall()]
        )
        
        self.model = model
        logger.info("Model built successfully")
        logger.info(f"Total parameters: {model.count_params():,}")
        
        return model
    
    def get_data_generators(self):
        """
        Create data generators for training and validation
        
        Returns:
            Tuple of (train_generator, validation_generator)
        """
        # Training data generator with augmentation
        train_datagen = ImageDataGenerator(
            rescale=1./255,
            rotation_range=AUGMENTATION_CONFIG['rotation_range'],
            width_shift_range=AUGMENTATION_CONFIG['width_shift_range'],
            height_shift_range=AUGMENTATION_CONFIG['height_shift_range'],
            horizontal_flip=AUGMENTATION_CONFIG['horizontal_flip'],
            zoom_range=AUGMENTATION_CONFIG['zoom_range'],
            fill_mode=AUGMENTATION_CONFIG['fill_mode'],
            brightness_range=AUGMENTATION_CONFIG.get('brightness_range', [0.8, 1.2])
        )
        
        # Validation data generator (only rescaling)
        val_datagen = ImageDataGenerator(rescale=1./255)
        
        # Load data from directories. If validation folder is empty, split from training set.
        validation_dir = DATA_DIR / 'validation'
        train_dir = DATA_DIR / 'train'

        # Check if validation folder has actual image files
        has_validation_data = False
        if validation_dir.exists():
            val_images = list(validation_dir.glob('**/*.jpg')) + list(validation_dir.glob('**/*.jpeg')) + list(validation_dir.glob('**/*.png'))
            has_validation_data = len(val_images) > 0

        if has_validation_data:
            train_generator = train_datagen.flow_from_directory(
                train_dir,
                target_size=self.input_shape[:2],
                batch_size=MODEL_CONFIG['batch_size'],
                class_mode='categorical',
                classes=WEATHER_CATEGORIES,
                shuffle=True
            )

            val_generator = val_datagen.flow_from_directory(
                validation_dir,
                target_size=self.input_shape[:2],
                batch_size=MODEL_CONFIG['batch_size'],
                class_mode='categorical',
                classes=WEATHER_CATEGORIES,
                shuffle=False
            )
        else:
            # Use validation split from training directory
            split = MODEL_CONFIG.get('validation_split', 0.15)
            train_datagen_with_split = ImageDataGenerator(
                rescale=1./255,
                rotation_range=AUGMENTATION_CONFIG['rotation_range'],
                width_shift_range=AUGMENTATION_CONFIG['width_shift_range'],
                height_shift_range=AUGMENTATION_CONFIG['height_shift_range'],
                horizontal_flip=AUGMENTATION_CONFIG['horizontal_flip'],
                zoom_range=AUGMENTATION_CONFIG['zoom_range'],
                fill_mode=AUGMENTATION_CONFIG['fill_mode'],
                brightness_range=AUGMENTATION_CONFIG.get('brightness_range', [0.8, 1.2]),
                validation_split=split
            )

            train_generator = train_datagen_with_split.flow_from_directory(
                train_dir,
                target_size=self.input_shape[:2],
                batch_size=MODEL_CONFIG['batch_size'],
                class_mode='categorical',
                classes=WEATHER_CATEGORIES,
                shuffle=True,
                subset='training'
            )

            val_generator = train_datagen_with_split.flow_from_directory(
                train_dir,
                target_size=self.input_shape[:2],
                batch_size=MODEL_CONFIG['batch_size'],
                class_mode='categorical',
                classes=WEATHER_CATEGORIES,
                shuffle=False,
                subset='validation'
            )
        
        logger.info(f"Training samples: {train_generator.samples}")
        logger.info(f"Validation samples: {val_generator.samples}")
        
        return train_generator, val_generator
    
    def get_callbacks(self):
        """
        Create training callbacks
        
        Returns:
            List of Keras callbacks
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Model checkpoint - save best model
        checkpoint = ModelCheckpoint(
            MODELS_DIR / 'checkpoints' / f'model_best_{timestamp}.h5',
            monitor='val_accuracy',
            save_best_only=True,
            mode='max',
            verbose=1
        )
        
        # Early stopping - stop if no improvement
        early_stop = EarlyStopping(
            monitor='val_loss',
            patience=5,
            restore_best_weights=True,
            verbose=1
        )
        
        # Reduce learning rate on plateau
        reduce_lr = ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=3,
            min_lr=1e-7,
            verbose=1
        )
        
        # TensorBoard logging
        tensorboard = TensorBoard(
            log_dir=MODELS_DIR.parent / 'logs' / 'tensorboard' / timestamp,
            histogram_freq=1
        )
        
        return [checkpoint, early_stop, reduce_lr, tensorboard]
    
    def train(self, epochs: int = None):
        """
        Train the model
        
        Args:
            epochs: Number of training epochs
            
        Returns:
            Training history
        """
        if self.model is None:
            self.build_model()
        
        epochs = epochs or MODEL_CONFIG['epochs']
        
        # Get data generators
        train_gen, val_gen = self.get_data_generators()
        
        # Get callbacks
        callbacks = self.get_callbacks()
        
        logger.info(f"Starting training for {epochs} epochs...")
        
        # Train model
        history = self.model.fit(
            train_gen,
            epochs=epochs,
            validation_data=val_gen,
            callbacks=callbacks,
            verbose=1
        )
        
        logger.info("Training completed!")
        
        # Save final model
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        model_path = MODELS_DIR / 'saved_models' / f'weather_model_{timestamp}.h5'
        self.model.save(model_path)
        logger.info(f"Model saved to {model_path}")
        
        # Save training history
        history_path = MODELS_DIR / 'saved_models' / f'history_{timestamp}.json'
        with open(history_path, 'w') as f:
            history_dict = {k: [float(v) for v in vals] for k, vals in history.history.items()}
            json.dump(history_dict, f, indent=2)
        
        return history
    
    def fine_tune(self, epochs: int = 10):
        """
        Fine-tune the model by unfreezing base model layers
        
        Args:
            epochs: Number of fine-tuning epochs
        """
        if self.model is None:
            raise ValueError("Model must be trained first")
        
        logger.info("Starting fine-tuning...")
        
        # Unfreeze base model
        self.model.layers[0].trainable = True
        
        # Recompile with lower learning rate
        self.model.compile(
            optimizer=Adam(learning_rate=self.learning_rate * 0.1),
            loss='categorical_crossentropy',
            metrics=['accuracy', tf.keras.metrics.Precision(), tf.keras.metrics.Recall()]
        )
        
        # Get data generators
        train_gen, val_gen = self.get_data_generators()
        
        # Get callbacks
        callbacks = self.get_callbacks()
        
        # Fine-tune
        history = self.model.fit(
            train_gen,
            epochs=epochs,
            validation_data=val_gen,
            callbacks=callbacks,
            verbose=1
        )
        
        # Save fine-tuned model
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        model_path = MODELS_DIR / 'saved_models' / f'weather_model_finetuned_{timestamp}.h5'
        self.model.save(model_path)
        logger.info(f"Fine-tuned model saved to {model_path}")
        
        return history
    
    def load_model(self, model_path: str):
        """
        Load a saved model
        
        Args:
            model_path: Path to saved model file
        """
        self.model = load_model(model_path)
        logger.info(f"Model loaded from {model_path}")
    
    def predict(self, image_array: np.ndarray) -> dict:
        """
        Make prediction on an image
        
        Args:
            image_array: Preprocessed image array (with batch dimension)
            
        Returns:
            Dictionary with prediction results
        """
        if self.model is None:
            raise ValueError("Model not loaded. Call build_model() or load_model() first")
        
        # Make prediction
        predictions = self.model.predict(image_array, verbose=0)[0]
        
        # Get predicted class
        predicted_idx = np.argmax(predictions)
        predicted_class = WEATHER_CATEGORIES[predicted_idx]
        confidence = float(predictions[predicted_idx])
        
        # All predictions
        all_predictions = {
            category: float(pred) 
            for category, pred in zip(WEATHER_CATEGORIES, predictions)
        }
        
        result = {
            'weather': predicted_class,
            'confidence': confidence,
            'all_predictions': all_predictions
        }
        
        return result


def train_weather_model():
    """Main function to train the weather classification model"""
    logger.info("=" * 50)
    logger.info("WEATHER BOT MODEL TRAINING")
    logger.info("=" * 50)
    
    # Check if training data exists
    train_dir = DATA_DIR / 'train'
    if not train_dir.exists() or not any(train_dir.iterdir()):
        logger.error(f"Training data not found in {train_dir}")
        logger.error("Please organize your data in the following structure:")
        logger.error(f"  {train_dir}/")
        logger.error("    ├── sunny/")
        logger.error("    ├── cloudy/")
        logger.error("    ├── rainy/")
        logger.error("    ├── foggy/")
        logger.error("    └── snowy/")
        return
    
    # Initialize and build model
    model = WeatherModel()
    model.build_model()
    
    # Print model summary
    model.model.summary()
    
    # Train model
    history = model.train()
    
    # Get final metrics
    final_accuracy = history.history['val_accuracy'][-1]
    logger.info(f"Final validation accuracy: {final_accuracy:.4f}")
    
    if final_accuracy >= MODEL_CONFIG['min_accuracy_threshold']:
        logger.info(f"✓ Model achieved target accuracy ({MODEL_CONFIG['min_accuracy_threshold']})")
    else:
        logger.warning(f"✗ Model below target accuracy. Consider:")
        logger.warning("  - Collecting more training data")
        logger.warning("  - Adjusting hyperparameters")
        logger.warning("  - Running fine-tuning")
    
    logger.info("Training complete!")


if __name__ == "__main__":
    train_weather_model()
