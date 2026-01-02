import ffmpeg
import os
import yt_dlp
import uuid

class AudioProcessor:
    @staticmethod
    def download_from_url(url, output_dir):
        """Downloads audio from YouTube/URL using yt-dlp."""
        try:
            filename = f"download_{uuid.uuid4().hex}"
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': os.path.join(output_dir, f'{filename}.%(ext)s'),
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'quiet': True,
                'no_warnings': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
                
            # Find the file (since ext might vary before conversion, but we forced mp3)
            # yt-dlp might keep original ext if postproc fails, but usually assumes success.
            # We expect filename.mp3
            final_path = os.path.join(output_dir, f"{filename}.mp3")
            if os.path.exists(final_path):
                return final_path
            return None
        except Exception as e:
            print(f"Download Error: {e}")
            return None
    @staticmethod
    def extract_audio(input_path, output_path):
        """Extracts audio from video file to MP3."""
        try:
            (
                ffmpeg
                .input(input_path)
                .output(output_path, acodec='mp3', ab='192k')
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            return True
        except ffmpeg.Error as e:
            print('FFmpeg Error:', e.stderr.decode('utf8'))
            return False

    @staticmethod
    def apply_lofi_effects(input_path, output_path, params):
        """
        Applies lofi effects via ffmpeg filter graphs.
        params:
            speed: float (0.5 - 2.0)
            volume: float (0.0 - 2.0)
            low_pass: int (Hz)
            flutter: int (depth 0-20)
            reverb: int (0-100 mix)
            pitch: int (cents, +/- 500) - Note: simple asetrate estimation
        """
        try:
            stream = ffmpeg.input(input_path)
            
            # Filter chain construction
            
            # 1. Pitch / Speed (Base)
            if 'pitch' in params and params['pitch'] != 0:
                 cents = params['pitch']
                 ratio = 2 ** (cents / 1200.0)
                 new_rate = int(44100 * ratio)
                 stream = stream.filter('asetrate', r=new_rate)
                 compensate = 1.0 / ratio
                 params['speed'] = params.get('speed', 1.0) * compensate
            
            if 'speed' in params and abs(params['speed'] - 1.0) > 0.01:
                 stream = stream.filter('atempo', params['speed'])

            # 2. EQ Bands (Dynamic Chain)
            if 'eq_bands' in params:
                for band in params['eq_bands']:
                    # equalizer=f=1000:width_type=q:width=1:g=2
                    stream = stream.filter('equalizer', f=band['f'], width_type='q', width=band['w'], g=band['g'])

            # 3. Tape Layers (Multiple Vibratos)
            if 'flutter_layers' in params:
                for layer in params['flutter_layers']:
                    stream = stream.filter('vibrato', f=layer['f'], d=layer['d'])

            # 4. Noise Synthesis (Advanced)
            # If noise requested, generate it and mix
            # Note: This is complex in ffmpeg-python without complex graphs.
            # We will use a simplified approach: Input -> [Filters] -> Split [Clean]
            # NoiseSrc -> [Volume] -> [Noise]
            # [Clean] + [Noise] -> Mix
            if 'noise' in params and params['noise']:
                # This requires a complex filter complex, which services.py current structure (linear stream) isn't perfectly set up for.
                # But we can assume 'stream' is a node.
                # Let's try to add one noise layer if multiple present (limit computation)
                
                # Pick dominant noise
                noise_type = 'pink' 
                noise_vol = 0
                if params['noise'].get('brown', 0) > noise_vol:
                    noise_type = 'brown'
                    noise_vol = params['noise']['brown']
                if params['noise'].get('white', 0) > noise_vol:
                    noise_type = 'white'
                    noise_vol = params['noise']['white']
                if params['noise'].get('pink', 0) > noise_vol:
                    noise_type = 'pink'
                    noise_vol = params['noise']['pink']

                if noise_vol > 0:
                    # Generate noise stream
                    # anoisesrc=color=pink:r=44100:d=DURATION (Need duration? usually infinite, require 'shortest' in amix)
                    noise = ffmpeg.input(f'anoisesrc=color={noise_type}:r=44100', f='lavfi')
                    noise = noise.filter('volume', volume=noise_vol)
                    
                    # Mix
                    stream = ffmpeg.filter([stream, noise], 'amix', inputs=2, duration='first')

            if 'volume' in params:
                 stream = stream.filter('volume', volume=params['volume'])

            (
                stream
                .output(output_path)
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            return True
        except ffmpeg.Error as e:
            print('FFmpeg Error:', e.stderr.decode('utf8'))
            return False
