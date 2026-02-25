import sys
import os
import pytest
import torch
import numpy as np
import re
import json
from unittest.mock import MagicMock, patch

# Add the project root to sys.path to allow importing from nodes/
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nodes.gemma_nodes import Gemma3NeuralLink
from nodes.memory_nodes import NeuralCache
from nodes.vision_nodes import NeuralVision
from nodes.logic_nodes import NeuralRouter, NeuralReformatter
from nodes.context_nodes import (
    NeuralTimeInfo, NeuralGeoLocation, NeuralWeatherSync, 
    NeuralLunarPhase, NeuralHolidayLogic, NeuralInspiration,
    NeuralNewsPulse, NeuralVisualPalette, NeuralSeasonSync, NeuralMarketMood
)
from nodes.control_nodes import NeuralControlHub
from nodes.math_nodes import NeuralMathArtist, NeuralAlgorithmicRenderer
from nodes.physics_nodes import NeuralQuantumObserver

# --- FIXTURES ---

@pytest.fixture
def mock_genai_client():
    with patch("google.genai.Client") as mock:
        yield mock

@pytest.fixture
def mock_requests():
    with patch("requests.get") as mock:
        yield mock

# --- TESTS ---

class TestGemma3NeuralLink:
    def test_gemma_link_init(self):
        node = Gemma3NeuralLink()
        assert node is not None

    def test_gemma_generate_success(self, mock_genai_client):
        node = Gemma3NeuralLink()
        mock_response = MagicMock()
        mock_response.text = "Mocked output"
        mock_genai_client.return_value.models.generate_content.return_value = mock_response
        
        res, history = node.generate("hi", "system", "model", 0.7, 100)
        assert res == "Mocked output"
        assert len(history) == 2

class TestNeuralCache:
    def test_cache_operations(self):
        node = NeuralCache()
        # Initialize with history
        history = [{"role": "user", "parts": [{"text": "hi"}]}]
        # Load/Update (signature: append_interaction, clear_cache, save_to_file, filename, chat_history, new_interaction)
        res_history, text = node.manage_cache(True, False, False, "test.json", history, [{"role": "model", "parts": [{"text": "hello"}]}])
        assert len(res_history) == 2
        assert "USER: hi" in text
        assert "MODEL: hello" in text
        # Clear
        res_history, text = node.manage_cache(False, True, False, "test.json", res_history, None)
        assert len(res_history) == 0

    def test_cache_persistence(self):
        node = NeuralCache()
        test_history = [{"role": "user", "parts": [{"text": "Hello"}]}]
        filename = "test_persist.json"
        
        # Save to file
        node.manage_cache(True, False, True, filename, chat_history=test_history)
        
        # Check if file exists in memory dir
        # Base path calculation matches the node logic
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        file_path = os.path.join(base_path, "memory", filename)
        assert os.path.exists(file_path)
        
        # Load from file (new instance, no linked history)
        node2 = NeuralCache()
        res, text = node2.manage_cache(False, False, False, filename)
        assert res == test_history
        
        # Cleanup
        if os.path.exists(file_path):
            os.remove(file_path)

class TestLogicNodes:
    def test_neural_router(self):
        node = NeuralRouter()
        # True case
        match, t_true, t_false = node.route("hello cyberpunk world", "Cyberpunk", False)
        assert match is True
        assert t_true == "hello cyberpunk world"
        assert t_false == ""
        # False case (case sensitive)
        match, t_true, t_false = node.route("hello cyberpunk world", "Cyberpunk", True)
        assert match is False

    def test_neural_reformatter(self):
        node = NeuralReformatter()
        # Stripping
        res = node.reformat("**Hello**\nWorld", True, True)
        assert res[0] == "Hello World"

class TestContextNodes:
    def test_time_info(self):
        node = NeuralTimeInfo()
        res = node.get_time("Only Date")
        assert len(res[0]) == 10

    def test_geo_location(self, mock_requests):
        node = NeuralGeoLocation()
        mock_requests.return_value.json.return_value = {
            "status": "success", "city": "Stockholm", "lat": 59.3, "lon": 18.0, "regionName": "AB", "country": "Sweden"
        }
        res = node.get_geo("", 0.0, 0.0) # Empty city triggers auto-detect in node logic normally
        assert "Stockholm" in res[0]
        assert res[1] == 59.3

    def test_weather_sync(self, mock_requests):
        node = NeuralWeatherSync()
        mock_requests.return_value.json.return_value = {
            "current_weather": {"temperature": 20.5, "windspeed": 10, "weathercode": 0}
        }
        # Passing string or empty city to avoid float/strip issues if they exist
        res = node.get_weather("Stockholm", 59.3, 18.0)
        assert "20.5°C" in res[0]

    def test_inspiration(self):
        node = NeuralInspiration()
        res = node.get_vibe()
        assert len(res[0]) > 0

class TestControlHub:
    def test_control_hub_parse(self, mock_genai_client):
        node = NeuralControlHub()
        mock_response = MagicMock()
        mock_response.text = '{"reasoning": "R", "float_a": 1.5, "float_b": 2.5, "int_a": 10, "int_b": 20, "bool": true}'
        mock_genai_client.return_value.models.generate_content.return_value = mock_response
        
        res = node.control("inst", "context", "model", 1.0, 1.0)
        assert res[0] == "R"
        assert res[1] == 1.5
        assert res[3] == 10
        assert res[5] is True

class TestMathNodes:
    def test_math_artist(self, mock_genai_client):
        node = NeuralMathArtist()
        mock_response = MagicMock()
        mock_response.text = '{"math_logic": "L", "python_snippet": "P", "visual_prompt": "V"}'
        mock_genai_client.return_value.models.generate_content.return_value = mock_response
        
        # We need to mock os.path.exists for the CSV loading
        with patch("os.path.exists", return_value=False):
            res = node.synthesize("1", "inst", "model")
            assert res[0] == "L"
            assert res[2] == "V"

    def test_algorithmic_renderer(self, mock_genai_client):
        node = NeuralAlgorithmicRenderer()
        mock_response = MagicMock()
        # Mocking valid python code
        code = 'def generate_image(w, h): return np.zeros((h, w, 3))'
        mock_response.text = f'{{"explanation": "E", "python_code": "{code}"}}'
        mock_genai_client.return_value.models.generate_content.return_value = mock_response
        
        with patch("os.path.exists", return_value=False):
            img, mask, log = node.render("1", 64, 64, "inst", "model")
            assert img.shape == (1, 64, 64, 3)
            assert mask.shape == (1, 64, 64)

class TestPhysicsNodes:
    def test_quantum_observer(self, mock_genai_client):
        node = NeuralQuantumObserver()
        mock_response = MagicMock()
        mock_response.text = '{"description": "D", "state_vector": "V", "visual_vibe": "B", "entropy": 0.5}'
        mock_genai_client.return_value.models.generate_content.return_value = mock_response
        
        res = node.observe("Entanglement", 0.7, 0.5, "model")
        assert res[0] == "D"
        assert res[2] == "B"
        assert res[3] == 0.5
