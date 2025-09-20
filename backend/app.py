from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
import os
import tempfile
import uuid
import logging
from backend.translator import translate_text
from backend.file_processor import FileProcessor
from backend.nigerian_tts import NigerianTTSEnhancer

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder="../static", template_folder="../templates")
CORS(app)

# Increase max content length for file uploads (10MB)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

# Available languages
LANGUAGES = {"yoruba": "Yoruba", "hausa": "Hausa", "igbo": "Igbo"}

# Create temporary directory for audio files if needed
TEMP_AUDIO_DIR = os.path.join(tempfile.gettempdir(), "edu_translator_audio")
if not os.path.exists(TEMP_AUDIO_DIR):
    os.makedirs(TEMP_AUDIO_DIR)

# Initialize file processor
file_processor = FileProcessor()

# Create temporary directory for file uploads
TEMP_UPLOAD_DIR = os.path.join(tempfile.gettempdir(), "edu_translator_uploads")
if not os.path.exists(TEMP_UPLOAD_DIR):
    os.makedirs(TEMP_UPLOAD_DIR)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/translate", methods=["POST"])
def translate():
    data = request.json

    if not data or "text" not in data or "target_language" not in data:
        return jsonify({"error": "Missing required parameters"}), 400

    text = data["text"]
    target_language = data["target_language"].lower()

    if target_language not in LANGUAGES:
        return jsonify(
            {
                "error": f"Unsupported language. Supported languages: {', '.join(LANGUAGES.keys())}"
            }
        ), 400

    translated_text = translate_text(text, target_language)

    return jsonify(
        {
            "original_text": text,
            "translated_text": translated_text,
            "target_language": LANGUAGES[target_language],
            "success": True,
        }
    )


@app.route("/api/text-to-speech", methods=["POST"])
def text_to_speech():
    """Enhanced text to speech conversion for Nigerian languages"""
    try:
        import uuid
        import asyncio
        from gtts import gTTS

        data = request.json

        if not data or "text" not in data or "language" not in data:
            return jsonify(
                {
                    "error": "Missing required parameters (text or language)",
                    "success": False,
                }
            ), 400

        text = data.get("text")
        language = data.get("language").lower()
        voice_gender = data.get("voice_gender", "female")  # Default to female voice
        speech_rate = data.get("speech_rate", "medium")  # Default to medium speech rate
        engine = data.get("engine", "auto")  # TTS engine: auto, gtts, edge, piper

        # Create unique filename for this audio
        audio_file = os.path.join(TEMP_AUDIO_DIR, f"speech_{uuid.uuid4()}.mp3")

        # Select the best TTS engine for the language
        if engine == "auto":
            if language in ["yoruba", "hausa", "igbo"]:
                if language == "yoruba":
                    engine = "edge"  # Edge TTS has better support for Yoruba
                else:
                    engine = (
                        "enhanced_gtts"  # Enhanced gTTS for other Nigerian languages
                    )
            else:
                engine = "gtts"  # Default to gTTS for other languages

        # Generate TTS with the selected engine
        if engine == "gtts":
            # Standard gTTS implementation
            # Note: gTTS doesn't support Nigerian languages, use English
            tts_lang_map = {
                "yoruba": "en",   # gTTS doesn't support Yoruba
                "hausa": "en",    # gTTS doesn't support Hausa
                "igbo": "en",     # gTTS doesn't support Igbo
                "english": "en",
            }
            tts_lang = tts_lang_map.get(language, "en")
            tts = gTTS(text=text, lang=tts_lang, slow=(speech_rate == "slow"))
            tts.save(audio_file)

        elif engine == "enhanced_gtts":
            # Enhanced gTTS with pronunciation improvements using Nigerian TTS Enhancer
            # Map our language codes to gTTS language codes
            # Note: gTTS doesn't support Nigerian languages directly, so we use English
            # The Nigerian TTS Enhancer will handle pronunciation improvements
            tts_lang_map = {
                "yoruba": "en",    # gTTS doesn't support Yoruba, use English
                "hausa": "en",     # gTTS doesn't support Hausa, use English
                "igbo": "en",      # gTTS doesn't support Igbo, use English
                "english": "en",
            }
            tts_lang = tts_lang_map.get(language, "en")

            # Use the Nigerian TTS Enhancer for text preprocessing
            if language in ["yoruba", "hausa", "igbo"]:
                # Create the enhancer for this language
                enhancer = NigerianTTSEnhancer(language)

                # Apply enhancer to improve pronunciation
                enhanced_text = enhancer.enhance_text(text)

                # Use the enhanced text
                text_for_tts = enhanced_text
            else:
                # For non-Nigerian languages, use original text
                text_for_tts = text

            # Skip phonemization for now due to espeak configuration issues
            # The Nigerian TTS Enhancer already provides good pronunciation improvements
            # TODO: Re-enable phonemization when espeak is properly configured
            print("Skipping phonemization - using enhanced text from Nigerian TTS Enhancer")

            # Create gTTS with adjusted parameters for Nigerian languages
            tts = gTTS(text=text_for_tts, lang=tts_lang, slow=(speech_rate == "slow"))
            tts.save(audio_file)

        elif engine == "edge":
            # Microsoft Edge TTS (better for some African languages)
            import edge_tts

            # Map our language codes to Edge TTS voices
            # Using more reliable voice codes for Nigerian languages
            edge_voice_map = {
                # Female voices - try more standard codes first
                "yoruba_female": "en-NG-EzinneNeural",   # Fallback to Nigerian English
                "hausa_female": "en-NG-EzinneNeural",    # Fallback to Nigerian English  
                "igbo_female": "en-NG-EzinneNeural",     # Fallback to Nigerian English
                "english_female": "en-NG-EzinneNeural",
                # Male voices - try more standard codes first
                "yoruba_male": "en-NG-AbeoNeural",       # Fallback to Nigerian English
                "hausa_male": "en-NG-AbeoNeural",        # Fallback to Nigerian English
                "igbo_male": "en-NG-AbeoNeural",         # Fallback to Nigerian English
                "english_male": "en-NG-AbeoNeural",
            }

            # Select voice based on language and gender
            voice_key = f"{language}_{voice_gender}"
            voice = edge_voice_map.get(
                voice_key, "en-NG-EzinneNeural"
            )  # Default to Nigerian English female

            # Set speech rate
            rate_map = {"slow": "-20%", "medium": "0%", "fast": "+20%"}
            rate = rate_map.get(speech_rate, "0%")

            # Apply speech rate using SSML if not default
            if rate != "0%":
                ssml_text = f'<speak><prosody rate="{rate}">{text}</prosody></speak>'
            else:
                ssml_text = text

            # Run edge-tts asynchronously with better error handling
            async def generate_speech():
                try:
                    communicate = edge_tts.Communicate(ssml_text, voice)
                    await communicate.save(audio_file)
                except Exception as e:
                    print(f"Edge TTS error with voice {voice}: {str(e)}")
                    # Try fallback with simpler voice
                    fallback_voice = "en-US-AriaNeural"  # US English as ultimate fallback
                    print(f"Trying fallback voice: {fallback_voice}")
                    communicate = edge_tts.Communicate(text, fallback_voice)  # Use plain text, not SSML
                    await communicate.save(audio_file)

            # Execute the async function
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(generate_speech())
                loop.close()
            except Exception as e:
                print(f"Edge TTS failed completely: {str(e)}")
                # Fall back to gTTS
                print("Falling back to gTTS...")
                tts = gTTS(text=text, lang="en", slow=(speech_rate == "slow"))
                tts.save(audio_file)

        elif engine == "piper":
            # Piper TTS (for best quality but requires model files)
            try:
                from piper import PiperVoice

                # Voice model paths - these would need to be downloaded
                model_paths = {
                    "yoruba": "/path/to/yoruba_model.onnx",  # These are placeholders
                    "hausa": "/path/to/hausa_model.onnx",  # Actual models would need
                    "igbo": "/path/to/igbo_model.onnx",  # to be downloaded
                    "english": "/path/to/english_ng_model.onnx",
                }

                # Check if we have a model for this language
                if language in model_paths and os.path.exists(model_paths[language]):
                    # Initialize Piper TTS with the appropriate model
                    voice = PiperVoice(model_path=model_paths[language])

                    # Adjust speech rate if needed
                    speech_rate_factor = {"slow": 0.8, "medium": 1.0, "fast": 1.2}
                    rate_factor = speech_rate_factor.get(speech_rate, 1.0)

                    # Generate speech directly to file
                    voice.synthesize(
                        text,
                        audio_file,
                        speaker=voice_gender,
                        length_scale=1 / rate_factor,
                    )
                else:
                    # Fall back to gTTS if model is not available
                    tts_lang_map = {
                        "yoruba": "en",   # gTTS doesn't support Yoruba
                        "hausa": "en",    # gTTS doesn't support Hausa
                        "igbo": "en",     # gTTS doesn't support Igbo
                        "english": "en",
                    }
                    tts_lang = tts_lang_map.get(language, "en")
                    tts = gTTS(text=text, lang=tts_lang, slow=(speech_rate == "slow"))
                    tts.save(audio_file)
            except ImportError:
                # Fall back to gTTS if Piper is not installed
                tts_lang_map = {
                    "yoruba": "en",   # gTTS doesn't support Yoruba
                    "hausa": "en",    # gTTS doesn't support Hausa
                    "igbo": "en",     # gTTS doesn't support Igbo
                    "english": "en",
                }
                tts_lang = tts_lang_map.get(language, "en")
                tts = gTTS(text=text, lang=tts_lang, slow=(speech_rate == "slow"))
                tts.save(audio_file)

        # Return the audio file
        return send_file(
            audio_file,
            mimetype="audio/mp3",
            as_attachment=True,
            download_name=f"speech_{language}.mp3",
        )

    except ImportError as e:
        return jsonify(
            {
                "error": f"Text-to-speech functionality is not fully available: {str(e)}",
                "success": False,
            }
        ), 500
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@app.route("/api/file-translate", methods=["POST"])
def file_translate():
    """Handle document file translations"""

    # Check if file and language are in request
    if "file" not in request.files or "target_language" not in request.form:
        return jsonify(
            {"error": "Missing file or target language", "success": False}
        ), 400

    uploaded_file = request.files["file"]
    target_language = request.form["target_language"].lower()

    # Check if filename is empty
    if uploaded_file.filename == "":
        return jsonify({"error": "No selected file", "success": False}), 400

    # Check if language is supported
    if target_language not in LANGUAGES:
        return jsonify(
            {
                "error": f"Unsupported language. Supported languages: {', '.join(LANGUAGES.keys())}",
                "success": False,
            }
        ), 400

    try:
        # Save the uploaded file temporarily
        temp_filepath = os.path.join(
            TEMP_UPLOAD_DIR, str(uuid.uuid4()) + "_" + uploaded_file.filename
        )
        uploaded_file.save(temp_filepath)

        # Process and translate the file
        extracted_content = file_processor.extract_text(temp_filepath)

        if not extracted_content:
            return jsonify(
                {
                    "error": "Could not extract content from file. Unsupported format.",
                    "success": False,
                }
            ), 400

        # Enhanced translation logic with chunked processing and error handling
        translated_content = {}
        
        try:
            # Translate main content with chunking for large texts
            main_content = extracted_content["content"]
            if len(main_content) > 1000:  # For large texts, translate in chunks
                translated_chunks = []
                chunk_size = 1000
                
                for i in range(0, len(main_content), chunk_size):
                    chunk = main_content[i:i + chunk_size]
                    # Ensure we don't break words
                    if i + chunk_size < len(main_content) and not chunk.endswith(' '):
                        # Find the last space to avoid breaking words
                        last_space = chunk.rfind(' ')
                        if last_space > chunk_size // 2:  # Only adjust if space is not too far back
                            chunk = chunk[:last_space]
                    
                    try:
                        translated_chunk = translate_text(chunk, target_language)
                        translated_chunks.append(translated_chunk)
                    except Exception as e:
                        logger.error(f"Error translating chunk {i//chunk_size + 1}: {str(e)}")
                        # Add original chunk with error marker
                        translated_chunks.append(f"[TRANSLATION ERROR] {chunk}")
                
                translated_content["content"] = " ".join(translated_chunks)
            else:
                # For smaller texts, translate all at once
                translated_content["content"] = translate_text(main_content, target_language)
            
            # Translate structured content if available
            translated_content["type"] = extracted_content["type"]
            translated_content["metadata"] = extracted_content["metadata"]
            
            # Translate structure elements for better document recreation
            structure = extracted_content.get("structure", {}).copy()
            
            # Translate paragraphs if available
            if "paragraphs" in structure and isinstance(structure["paragraphs"], list):
                translated_paragraphs = []
                for para in structure["paragraphs"]:
                    if isinstance(para, dict) and "content" in para:
                        try:
                            translated_para = para.copy()
                            translated_para["content"] = translate_text(para["content"], target_language)
                            translated_paragraphs.append(translated_para)
                        except Exception as e:
                            logger.error(f"Error translating paragraph: {str(e)}")
                            # Keep original with error marker
                            error_para = para.copy()
                            error_para["content"] = f"[TRANSLATION ERROR] {para['content']}"
                            translated_paragraphs.append(error_para)
                    elif isinstance(para, str):
                        try:
                            translated_paragraphs.append(translate_text(para, target_language))
                        except Exception as e:
                            logger.error(f"Error translating paragraph: {str(e)}")
                            translated_paragraphs.append(f"[TRANSLATION ERROR] {para}")
                    else:
                        translated_paragraphs.append(para)  # Keep as-is if not translatable
                structure["paragraphs"] = translated_paragraphs
            
            # Translate pages if available (for PDFs)
            if "pages" in structure and isinstance(structure["pages"], list):
                translated_pages = []
                for page in structure["pages"]:
                    if isinstance(page, dict) and "content" in page:
                        try:
                            translated_page = page.copy()
                            translated_page["content"] = translate_text(page["content"], target_language)
                            translated_pages.append(translated_page)
                        except Exception as e:
                            logger.error(f"Error translating page {page.get('page_number', 'unknown')}: {str(e)}")
                            # Keep original with error marker
                            error_page = page.copy()
                            error_page["content"] = f"[TRANSLATION ERROR] {page['content']}"
                            translated_pages.append(error_page)
                    else:
                        translated_pages.append(page)  # Keep as-is if not translatable
                structure["pages"] = translated_pages
            
            # Translate slides if available (for PowerPoint)
            if "slides" in structure and isinstance(structure["slides"], list):
                translated_slides = []
                for slide in structure["slides"]:
                    if isinstance(slide, dict):
                        translated_slide = slide.copy()
                        # Translate slide content
                        if "content" in slide:
                            try:
                                translated_slide["content"] = translate_text(slide["content"], target_language)
                            except Exception as e:
                                logger.error(f"Error translating slide content: {str(e)}")
                                translated_slide["content"] = f"[TRANSLATION ERROR] {slide['content']}"
                        
                        # Translate slide title if available
                        if "title" in slide:
                            try:
                                translated_slide["title"] = translate_text(slide["title"], target_language)
                            except Exception as e:
                                logger.error(f"Error translating slide title: {str(e)}")
                                translated_slide["title"] = f"[TRANSLATION ERROR] {slide['title']}"
                        
                        translated_slides.append(translated_slide)
                    else:
                        translated_slides.append(slide)  # Keep as-is if not translatable
                structure["slides"] = translated_slides
            
            translated_content["structure"] = structure
            
        except Exception as e:
            logger.error(f"Error during file translation: {str(e)}")
            return jsonify(
                {
                    "error": f"Translation failed: {str(e)}",
                    "success": False,
                }
            ), 500

        # Create translated document in original format
        translated_file_path, mime_type = file_processor.create_translated_document(
            translated_content,
            target_language,
            os.path.basename(uploaded_file.filename),
        )

        # Clean up original uploaded file
        if os.path.exists(temp_filepath):
            os.remove(temp_filepath)

        # Return the file for download
        return send_file(
            translated_file_path,
            mimetype=mime_type,
            as_attachment=True,
            download_name=f"translated_{target_language}_{os.path.basename(uploaded_file.filename)}",
        )

    except Exception as e:
        return jsonify(
            {"error": f"Translation failed: {str(e)}", "success": False}
        ), 500


@app.route("/api/languages", methods=["GET"])
def get_languages():
    return jsonify(LANGUAGES)


@app.route("/api/tts-options", methods=["GET"])
def get_tts_options():
    """Get available TTS options for languages"""

    # Test which TTS engines are available
    engines = ["gtts"]  # gTTS is always available

    try:
        import edge_tts

        engines.append("edge")
    except ImportError:
        pass

    try:
        from piper import PiperVoice

        engines.append("piper")
    except ImportError:
        pass

    # Define voice options
    # Note: Using Nigerian English voices as fallback since native voices may not be available
    voices = {
        "yoruba": {"female": ["en-NG-EzinneNeural"], "male": ["en-NG-AbeoNeural"]},
        "hausa": {"female": ["en-NG-EzinneNeural"], "male": ["en-NG-AbeoNeural"]},
        "igbo": {"female": ["en-NG-EzinneNeural"], "male": ["en-NG-AbeoNeural"]},
    }

    # Options data
    options = {
        "engines": engines,
        "voices": voices,
        "rates": ["slow", "medium", "fast"],
        "recommended": {
            "yoruba": "edge",
            "hausa": "enhanced_gtts",
            "igbo": "enhanced_gtts",
        },
    }

    return jsonify(options)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
