"""IG token: decrypt ig_token.enc (RSA-OAEP) with ig_priv.enc (AES, pass THREADS_KEY). Falls back to secret IG_TOKEN."""
import base64, os, subprocess, tempfile
def get():
    k = os.environ.get("THREADS_KEY", "")
    if k and os.path.exists("ig_token.enc") and os.path.exists("ig_priv.enc"):
        try:
            pem = subprocess.run(["openssl","enc","-d","-aes-256-cbc","-pbkdf2","-a","-A","-pass","env:THREADS_KEY","-in","ig_priv.enc"],capture_output=True,check=True).stdout
            with tempfile.NamedTemporaryFile(delete=False) as f: f.write(pem); kp = f.name
            t = subprocess.run(["openssl","pkeyutl","-decrypt","-inkey",kp,"-pkeyopt","rsa_padding_mode:oaep"],
                               input=base64.b64decode(open("ig_token.enc").read()),capture_output=True,check=True).stdout.decode().strip()
            os.unlink(kp)
            if t: return t
        except Exception as e: print("ig_token.enc decrypt failed, using secret:", e)
    return os.environ["IG_TOKEN"]
