import joblib
import os
import numpy as np

# Use absolute paths to avoid issues in production
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, 'ml_engine', 'career_model.pkl')
ENCODER_PATH = os.path.join(BASE_DIR, 'ml_engine', 'label_encoder.pkl')

class PredictionService:
    _model = None
    _encoder = None

    @classmethod
    def load_model(cls):
        if cls._model is None:
            if not os.path.exists(MODEL_PATH):
                raise FileNotFoundError(f"Model file not found at {MODEL_PATH}")
            cls._model = joblib.load(MODEL_PATH)
            cls._encoder = joblib.load(ENCODER_PATH)
        return cls._model, cls._encoder

    @classmethod
    def reload_model(cls):
        cls._model = None
        cls._encoder = None
        return cls.load_model()

    @classmethod
    def predict(cls, data):
        """
        data: dict containing feature values
        """
        model, encoder = cls.load_model()
        
        # Mapping stream string to numeric
        stream_map = {'science': 0, 'commerce': 1, 'arts': 2}
        stream_val = stream_map.get(data.get('stream', 'science').lower(), 0)
        
        # Ensure feature order matches training:
        # tenth_percentage, twelfth_percentage, stream, logical_reasoning, 
        # coding_skills, communication_skills, creative_writing
        features = [
            float(data.get('tenth_percentage', 0)),
            float(data.get('twelfth_percentage', 0)),
            stream_val,
            int(data.get('logical_reasoning', 0)),
            int(data.get('coding_skills', 0)),
            int(data.get('communication_skills', 0)),
            int(data.get('creative_writing', 0))
        ]
        
        features_array = np.array([features])
        prediction_encoded = model.predict(features_array)[0]
        prediction_label = encoder.inverse_transform([prediction_encoded])[0]
        
        # Get probability/confidence
        probabilities = model.predict_proba(features_array)[0]
        confidence = float(np.max(probabilities))
        
        return {
            'prediction': prediction_label,
            'confidence': confidence,
            'all_probabilities': {
                label: float(prob) 
                for label, prob in zip(encoder.classes_, probabilities)
            }
        }
