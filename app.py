import base64
import json
import requests
import struct
from datetime import datetime
from flask import Flask, request, jsonify, render_template_string
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from google.protobuf import descriptor as _descriptor
from google.protobuf import descriptor_pool as _descriptor_pool
from google.protobuf import symbol_database as _symbol_database
from google.protobuf.internal import builder as _builder
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)

EMOTE_DATA_HEX = "CA F6 83 22 2A 25 C7 BE FE B5 1F 59 54 4D B3 13"
EMOTE_DATA = bytes.fromhex(EMOTE_DATA_HEX.replace(" ", ""))

REGION_SERVER_MAP = {
    "BD": "https://clientbp.ggpolarbear.com",
    "IND": "https://client.ind.freefiremobile.com",
    "PK": "https://clientbp.ggpolarbear.com",
    "ME": "https://clientbp.ggpolarbear.com",
    "VN": "https://clientbp.ggpolarbear.com",
    "SG": "https://clientbp.ggpolarbear.com",
    "ID": "https://clientbp.ggpolarbear.com",
    "TH": "https://clientbp.ggpolarbear.com",
    "BR": "https://client.us.freefiremobile.com",
    "NA": "https://client.us.freefiremobile.com",
    "US": "https://client.us.freefiremobile.com",
    "RU": "https://clientbp.ggpolarbear.com",
}

BASE_HEADERS = {
    "Accept-Encoding": "gzip",
    "Connection":      "Keep-Alive",
    "Content-Type":    "application/x-www-form-urlencoded",
    "Authorization":   "Bearer PLACEHOLDER",
    "ReleaseVersion":  "OB54",
    "User-Agent":      "FUHX/1.0",
    "X-GA":            "v1 1",
    "X-Unity-Version": "2018.4.11f1",
}

OAUTH_URL = "https://100067.connect.garena.com/oauth/guest/token/grant"
MAJOR_LOGIN_URL = "https://loginbp.ggblueshark.com/MajorLogin"
CLIENT_ID = "100067"
CLIENT_SECRET = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"

AES_KEY = b'Yg&tc%DEuh6%Zc^8'
AES_IV = b'6oyZDr22E3ychjM%'

_sym_db = _symbol_database.Default()
DESCRIPTOR = _descriptor_pool.Default().AddSerializedFile(b'\n\x13MajorLoginReq.proto\"5\n\x0cGameSecurity\x12\x0f\n\x07version\x18\x06 \x01(\x05\x12\x14\n\x0chidden_value\x18\x08 \x01(\x04\"\xfa\n\n\nMajorLogin\x12\x12\n\nevent_time\x18\x03 \x01(\x09\x12\x11\n\tgame_name\x18\x04 \x01(\x09\x12\x13\n\x0bplatform_id\x18\x05 \x01(\x05\x12\x16\n\x0eclient_version\x18\x07 \x01(\x09\x12\x17\n\x0fsystem_software\x18\x08 \x01(\x09\x12\x17\n\x0fsystem_hardware\x18\t \x01(\x09\x12\x18\n\x10telecom_operator\x18\n \x01(\x09\x12\x14\n\x0cnetwork_type\x18\x0b \x01(\x09\x12\x14\n\x0cscreen_width\x18\x0c \x01(\x0d\x12\x15\n\rscreen_height\x18\r \x01(\x0d\x12\x12\n\nscreen_dpi\x18\x0e \x01(\x09\x12\x19\n\x11processor_details\x18\x0f \x01(\x09\x12\x0e\n\x06memory\x18\x10 \x01(\x0d\x12\x14\n\x0cgpu_renderer\x18\x11 \x01(\x09\x12\x13\n\x0bgpu_version\x18\x12 \x01(\x09\x12\x18\n\x10unique_device_id\x18\x13 \x01(\x09\x12\x11\n\tclient_ip\x18\x14 \x01(\x09\x12\x10\n\x08language\x18\x15 \x01(\x09\x12\x0f\n\x07open_id\x18\x16 \x01(\x09\x12\x14\n\x0copen_id_type\x18\x17 \x01(\x09\x12\x13\n\x0bdevice_type\x18\x18 \x01(\x09\x12\'\n\x10memory_available\x18\x19 \x01(\x0b2\x0d.GameSecurity\x12\x14\n\x0caccess_token\x18\x1d \x01(\x09\x12\x17\n\x0fplatform_sdk_id\x18\x1e \x01(\x05\x12\x1a\n\x12network_operator_a\x18) \x01(\x09\x12\x16\n\x0enetwork_type_a\x18* \x01(\x09\x12\x1c\n\x14client_using_version\x18\x39 \x01(\x09\x12\x1e\n\x16external_storage_total\x18< \x01(\x05\x12\"\n\x1aexternal_storage_available\x18= \x01(\x05\x12\x1e\n\x16internal_storage_total\x18> \x01(\x05\x12\"\n\x1ainternal_storage_available\x18? \x01(\x05\x12#\n\x1bgame_disk_storage_available\x18@ \x01(\x05\x12\x1f\n\x17game_disk_storage_total\x18A \x01(\x05\x12%\n\x1dexternal_sdcard_avail_storage\x18\x42 \x01(\x05\x12%\n\x1dexternal_sdcard_total_storage\x18\x43 \x01(\x05\x12\x10\n\x08login_by\x18I \x01(\x05\x12\x14\n\x0clibrary_path\x18J \x01(\x09\x12\x12\n\nreg_avatar\x18L \x01(\x05\x12\x15\n\rlibrary_token\x18M \x01(\x09\x12\x14\n\x0cchannel_type\x18N \x01(\x05\x12\x10\n\x08cpu_type\x18O \x01(\x05\x12\x18\n\x10cpu_architecture\x18Q \x01(\x09\x12\x1b\n\x13client_version_code\x18S \x01(\x09\x12\x14\n\x0cgraphics_api\x18V \x01(\x09\x12\x1d\n\x15supported_astc_bitset\x18W \x01(\x0d\x12\x1a\n\x12login_open_id_type\x18X \x01(\x05\x12\x18\n\x10analytics_detail\x18Y \x01(\x0c\x12\x14\n\x0cloading_time\x18\\ \x01(\x0d\x12\x17\n\x0frelease_channel\x18] \x01(\x09\x12\x12\n\nextra_info\x18^ \x01(\x09\x12 \n\x18android_engine_init_flag\x18_ \x01(\x0d\x12\x0f\n\x07if_push\x18a \x01(\x05\x12\x0e\n\x06is_vpn\x18b \x01(\x05\x12\x1c\n\x14origin_platform_type\x18c \x01(\x09\x12\x1d\n\x15primary_platform_type\x18d \x01(\x09b\x06proto3')
_globals = globals()
_builder.BuildMessageAndEnumDescriptors(DESCRIPTOR, _globals)
_builder.BuildTopDescriptorsAndMessages(DESCRIPTOR, 'MajorLoginReq_pb2', _globals)
if not _descriptor._USE_C_DESCRIPTORS:
  DESCRIPTOR._loaded_options = None
  _globals['_MAJORLOGIN']._serialized_start = 24
  _globals['_MAJORLOGIN']._serialized_end = 1426
  _globals['_GAMESECURITY']._serialized_start = 1428
  _globals['_GAMESECURITY']._serialized_end = 1481
MajorLogin = _globals['MajorLogin']
GameSecurity = _globals['GameSecurity']

DESCRIPTOR2 = _descriptor_pool.Default().AddSerializedFile(b'\n\x13MajorLoginRes.proto\"|\n\x0dMajorLoginRes\x12\x13\n\x0baccount_uid\x18\x01 \x01(\x04\x12\x0e\n\x06region\x18\x02 \x01(\x09\x12\r\n\x05token\x18\x08 \x01(\x09\x12\x0b\n\x03url\x18\n \x01(\x09\x12\x11\n\ttimestamp\x18\x15 \x01(\x03\x12\x0b\n\x03key\x18\x16 \x01(\x0c\x12\n\n\x02iv\x18\x17 \x01(\x0cb\x06proto3')
_globals2 = globals()
_builder.BuildMessageAndEnumDescriptors(DESCRIPTOR2, _globals2)
_builder.BuildTopDescriptorsAndMessages(DESCRIPTOR2, 'MajorLoginRes_pb2', _globals2)
if not _descriptor._USE_C_DESCRIPTORS:
  DESCRIPTOR2._loaded_options = None
  _globals2['_MAJORLOGINRES']._serialized_start = 23
  _globals2['_MAJORLOGINRES']._serialized_end = 147
MajorLoginRes = _globals2['MajorLoginRes']

def encrypt_aes(data: bytes) -> bytes:
    cipher = AES.new(AES_KEY, AES.MODE_CBC, AES_IV)
    return cipher.encrypt(pad(data, AES.block_size))

def decrypt_aes(data: bytes) -> bytes:
    cipher = AES.new(AES_KEY, AES.MODE_CBC, AES_IV)
    return unpad(cipher.decrypt(data), AES.block_size)

def try_decrypt_body(body: bytes) -> bytes:
    if len(body) % 16 == 0:
        try:
            return decrypt_aes(body)
        except Exception:
            pass
    return body

def parse_protobuf_to_dict(data: bytes) -> any:
    def decode_varint(buf, pos):
        result = 0
        shift = 0
        while pos < len(buf):
            byte = buf[pos]
            result |= (byte & 0x7F) << shift
            pos += 1
            if not (byte & 0x80):
                break
            shift += 7
        return result, pos

    def parse_value(wire_type, buf, pos):
        if wire_type == 0:
            val, new_pos = decode_varint(buf, pos)
            return val, new_pos
        elif wire_type == 1:
            val = struct.unpack('<d', buf[pos:pos+8])[0]
            return val, pos + 8
        elif wire_type == 2:
            length, new_pos = decode_varint(buf, pos)
            value_bytes = buf[new_pos:new_pos+length]
            new_pos += length
            try:
                sub_dict = parse_protobuf_to_dict(value_bytes)
                if sub_dict:
                    return sub_dict, new_pos
            except:
                pass
            return value_bytes.hex(), new_pos
        elif wire_type == 5:
            val = struct.unpack('<f', buf[pos:pos+4])[0]
            return val, pos + 4
        return None, pos

    result = {}
    pos = 0
    while pos < len(data):
        if pos >= len(data):
            break
        tag, pos = decode_varint(data, pos)
        if pos >= len(data):
            break
        field_number = tag >> 3
        wire_type = tag & 0x07
        val, pos = parse_value(wire_type, data, pos)
        if field_number in result:
            if not isinstance(result[field_number], list):
                result[field_number] = [result[field_number]]
            result[field_number].append(val)
        else:
            result[field_number] = val
    return result

def format_body_preview(body: bytes) -> str:
    if not body:
        return ""
    decrypted = try_decrypt_body(body)
    if decrypted != body:
        try:
            parsed = parse_protobuf_to_dict(decrypted)
            if parsed:
                return json.dumps(parsed, indent=2)
        except:
            pass
        try:
            return decrypted.decode('utf-8')
        except:
            return decrypted.hex()
    try:
        parsed = parse_protobuf_to_dict(body)
        if parsed:
            return json.dumps(parsed, indent=2)
    except:
        pass
    try:
        text = body.decode('utf-8')
        if all(32 <= c < 127 or c in (9, 10, 13) for c in text):
            return text
        return text
    except:
        return body.hex()

def build_major_login_payload(open_id: str, access_token: str, platform_type: int) -> bytes:
    major = MajorLogin()
    major.event_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    major.game_name = "free fire"
    major.platform_id = 1
    major.client_version = "1.123.1"
    major.system_software = "Android OS 9 / API-28 (PQ3B.190801.10101846/G9650ZHU2ARC6)"
    major.system_hardware = "Handheld"
    major.telecom_operator = "Verizon"
    major.network_type = "WIFI"
    major.screen_width = 1920
    major.screen_height = 1080
    major.screen_dpi = "280"
    major.processor_details = "ARM64 FP ASIMD AES VMH | 2865 | 4"
    major.memory = 3003
    major.gpu_renderer = "Adreno (TM) 640"
    major.gpu_version = "OpenGL ES 3.1 v1.46"
    major.unique_device_id = "Google|34a7dcdf-a7d5-4cb6-8d7e-3b0e448a0c57"
    major.client_ip = "223.191.51.89"
    major.language = "en"
    major.open_id = open_id
    major.open_id_type = "4"
    major.device_type = "Handheld"
    major.memory_available.version = 55
    major.memory_available.hidden_value = 81
    major.access_token = access_token
    major.platform_sdk_id = 1
    major.network_operator_a = "Verizon"
    major.network_type_a = "WIFI"
    major.client_using_version = "7428b253defc164018c604a1ebbfebdf"
    major.external_storage_total = 36235
    major.external_storage_available = 31335
    major.internal_storage_total = 2519
    major.internal_storage_available = 703
    major.game_disk_storage_available = 25010
    major.game_disk_storage_total = 26628
    major.external_sdcard_avail_storage = 32992
    major.external_sdcard_total_storage = 36235
    major.login_by = 3
    major.library_path = "/data/app/com.dts.freefireth-YPKM8jHEwAJlhpmhDhv5MQ==/lib/arm64"
    major.reg_avatar = 1
    major.library_token = "5b892aaabd688e571f688053118a162b|/data/app/com.dts.freefireth-YPKM8jHEwAJlhpmhDhv5MQ==/base.apk"
    major.channel_type = 3
    major.cpu_type = 2
    major.cpu_architecture = "64"
    major.client_version_code = "2019118695"
    major.graphics_api = "OpenGLES2"
    major.supported_astc_bitset = 16383
    major.login_open_id_type = 4
    major.analytics_detail = b"FwQVTgUPX1UaUllDDwcWCRBpWA0FUgsvA1snWlBaO1kFYg=="
    major.loading_time = 13564
    major.release_channel = "android"
    major.extra_info = "KqsHTymw5/5GB23YGniUYN2/q47GATrq7eFeRatf0NkwLKEMQ0PK5BKEk72dPflAxUlEBir6Vtey83XqF593qsl8hwY="
    major.android_engine_init_flag = 110009
    major.if_push = 1
    major.is_vpn = 1
    major.origin_platform_type = str(platform_type)
    major.primary_platform_type = str(platform_type)
    return major.SerializeToString()

def perform_major_login(open_id: str, access_token: str, platform_type: int):
    payload = build_major_login_payload(open_id, access_token, platform_type)
    encrypted_payload = encrypt_aes(payload)
    try:
        resp = requests.post(MAJOR_LOGIN_URL, data=encrypted_payload, headers=BASE_HEADERS, timeout=15, verify=False)
        if resp.status_code != 200:
            return None
        data = resp.content
        if len(data) % 16 == 0:
            try:
                decrypted = decrypt_aes(data)
                res = MajorLoginRes()
                res.ParseFromString(decrypted)
                if res.token:
                    return {
                        "account_uid": str(res.account_uid),
                        "region": res.region,
                        "token": res.token,
                        "url": res.url,
                        "timestamp": res.timestamp,
                        "key": res.key.hex() if res.key else None,
                        "iv": res.iv.hex() if res.iv else None
                    }
            except:
                pass
        try:
            res = MajorLoginRes()
            res.ParseFromString(data)
            if res.token:
                return {
                    "account_uid": str(res.account_uid),
                    "region": res.region,
                    "token": res.token,
                    "url": res.url,
                    "timestamp": res.timestamp,
                    "key": res.key.hex() if res.key else None,
                    "iv": res.iv.hex() if res.iv else None
                }
        except:
            pass
        return None
    except Exception as e:
        return None

def major_login_with_retry(open_id: str, access_token: str):
    for pt in [2, 3, 4, 6, 8]:
        result = perform_major_login(open_id, access_token, pt)
        if result:
            result["platform_type_used"] = pt
            return result
    return None

def generate_access_token(uid: str, password: str):
    headers = {
        "Host": "100067.connect.garena.com",
        "User-Agent": "FUHX/1.0",
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "close"
    }
    data = {
        "uid": uid, "password": password, "response_type": "token",
        "client_type": "2", "client_secret": CLIENT_SECRET, "client_id": CLIENT_ID
    }
    try:
        resp = requests.post(OAUTH_URL, headers=headers, data=data, timeout=15, verify=False)
        if resp.status_code == 200:
            resp_data = resp.json()
            return resp_data.get("open_id"), resp_data.get("access_token"), None
        else:
            try:
                error_data = resp.json()
                return None, None, f"HTTP {resp.status_code}: {error_data}"
            except:
                return None, None, f"HTTP {resp.status_code}: {resp.text[:200]}"
    except Exception as e:
        return None, None, str(e)

def inspect_token(access_token: str):
    url = f"https://100067.connect.garena.com/oauth/token/inspect?token={access_token}"
    try:
        resp = requests.get(url, timeout=10, verify=False)
        if resp.status_code == 200:
            return resp.json().get("open_id"), None
        return None, f"Inspect failed HTTP {resp.status_code}"
    except Exception as e:
        return None, str(e)

def decode_jwt_payload(token):
    try:
        parts = token.split('.')
        if len(parts) != 3:
            return None
        payload_b64 = parts[1]
        payload_b64 += '=' * ((4 - len(payload_b64) % 4) % 4)
        payload_bytes = base64.urlsafe_b64decode(payload_b64)
        return json.loads(payload_bytes)
    except Exception:
        return None

def get_region_from_payload(payload):
    return payload.get("noti_region") or payload.get("lock_region")

def select_server_url(region):
    return REGION_SERVER_MAP.get(region)

def send_emote_request(jwt, base_url):
    url = f"{base_url}/ChooseEmote"
    headers = BASE_HEADERS.copy()
    headers["Authorization"] = f"Bearer {jwt}"
    return requests.post(url, headers=headers, data=EMOTE_DATA)

def build_response(success, region, status_code, body, error_msg=None):
    body_preview = format_body_preview(body)
    response_data = {
        "success": success,
        "region": region,
        "status_code": status_code,
        "body_preview": body_preview,
    }
    if error_msg:
        response_data["error"] = error_msg
    if "BR_INVENTORY_NOT_ENOUGH_ITEMS" in body_preview:
        response_data["hint"] = "EMOTE Not in the vault please buy it"
    return jsonify(response_data)

def perform_emote_flow(jwt_token):
    payload = decode_jwt_payload(jwt_token)
    if not payload:
        return build_response(False, "unknown", 400, b"", "Invalid JWT token")
    region = get_region_from_payload(payload)
    if not region:
        return build_response(False, "unknown", 400, b"", "Region not found in JWT")
    server_url = select_server_url(region)
    if not server_url:
        return build_response(False, region, 400, b"", f"No server configured for region {region}")
    try:
        resp = send_emote_request(jwt_token, server_url)
    except requests.exceptions.RequestException as e:
        return build_response(False, region, 500, b"", f"Request failed: {str(e)}")
    success = resp.status_code == 200
    return build_response(success, region, resp.status_code, resp.content)


# =====================================================================
# HTML TEMPLATE (embedded — no separate files needed)
# =====================================================================
INDEX_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>FX HI EMOTE EQUIP</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Rajdhani:wght@500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
<style>
  :root{
    --bg:#0A0C10;
    --panel:rgba(255,255,255,0.04);
    --panel-border:rgba(255,255,255,0.08);
    --flame:#FF5E1A;
    --flame-soft:rgba(255,94,26,0.15);
    --cyan:#22E5D6;
    --text:#EAEDF2;
    --dim:#7C8494;
    --danger:#FF4D5E;
    --ok:#3EE07C;
  }
  *{box-sizing:border-box; margin:0; padding:0;}
  html,body{
    background:var(--bg);
    color:var(--text);
    font-family:'JetBrains Mono', monospace;
    min-height:100vh;
    overflow-x:hidden;
  }
  body{
    background-image:
      radial-gradient(circle at 15% 10%, rgba(255,94,26,0.10), transparent 40%),
      radial-gradient(circle at 85% 85%, rgba(34,229,214,0.08), transparent 45%);
  }
  .scanlines{
    position:fixed; inset:0; pointer-events:none; z-index:5;
    background:repeating-linear-gradient(0deg, rgba(255,255,255,0.015) 0px, rgba(255,255,255,0.015) 1px, transparent 1px, transparent 3px);
    mix-blend-mode:overlay;
  }
  header{
    padding:48px 24px 24px;
    max-width:920px;
    margin:0 auto;
    position:relative;
  }
  .eyebrow{
    font-family:'Rajdhani', sans-serif;
    font-weight:600;
    letter-spacing:0.35em;
    font-size:12px;
    color:var(--flame);
    text-transform:uppercase;
  }
  h1{
    font-family:'Rajdhani', sans-serif;
    font-weight:700;
    font-size:clamp(32px, 6vw, 52px);
    letter-spacing:0.02em;
    margin-top:6px;
    line-height:1;
  }
  h1 span{color:var(--flame);}
  .sub{
    color:var(--dim);
    margin-top:14px;
    font-size:13px;
    line-height:1.6;
    max-width:560px;
  }
  main{
    max-width:920px;
    margin:0 auto;
    padding:0 24px 80px;
    display:flex;
    flex-direction:column;
    gap:22px;
  }
  .panel{
    background:var(--panel);
    border:1px solid var(--panel-border);
    border-radius:14px;
    backdrop-filter:blur(18px);
    -webkit-backdrop-filter:blur(18px);
    padding:26px;
    position:relative;
    overflow:hidden;
    transition:border-color .25s ease, transform .25s ease;
    opacity:0;
    transform:translateY(18px);
    animation:panel-in .6s ease forwards;
  }
  .panel:nth-of-type(1){ animation-delay:.05s; }
  .panel:nth-of-type(2){ animation-delay:.18s; }
  .panel:nth-of-type(3){ animation-delay:.31s; }
  @keyframes panel-in{
    to{ opacity:1; transform:translateY(0); }
  }
  .panel::before{
    content:'';
    position:absolute; top:0; left:0; right:0; height:1px;
    background:linear-gradient(90deg, transparent, rgba(255,255,255,0.25), transparent);
  }
  .panel:hover{ border-color:rgba(255,94,26,0.35); }
  .panel-head{
    display:flex;
    align-items:baseline;
    gap:14px;
    margin-bottom:6px;
  }
  .mode-tag{
    font-family:'Rajdhani', sans-serif;
    font-weight:700;
    font-size:12px;
    letter-spacing:0.2em;
    color:var(--flame);
    border:1px solid rgba(255,94,26,0.4);
    padding:3px 9px;
    border-radius:6px;
    background:var(--flame-soft);
  }
  .panel h2{
    font-family:'Rajdhani', sans-serif;
    font-size:20px;
    font-weight:600;
    letter-spacing:0.02em;
  }
  .panel-desc{
    color:var(--dim);
    font-size:12.5px;
    margin:8px 0 18px;
    line-height:1.6;
  }
  .field{
    margin-bottom:14px;
  }
  label{
    display:block;
    font-size:11px;
    letter-spacing:0.1em;
    color:var(--dim);
    text-transform:uppercase;
    margin-bottom:6px;
  }
  input{
    width:100%;
    background:rgba(0,0,0,0.35);
    border:1px solid rgba(255,255,255,0.10);
    border-radius:8px;
    padding:11px 12px;
    color:var(--text);
    font-family:'JetBrains Mono', monospace;
    font-size:13px;
    outline:none;
    transition:border-color .2s ease, background .2s ease;
  }
  input:focus{
    border-color:var(--cyan);
    background:rgba(0,0,0,0.5);
  }
  .row{
    display:grid;
    grid-template-columns:1fr 1fr;
    gap:12px;
  }
  @media (max-width:560px){ .row{grid-template-columns:1fr;} }
  button.fire{
    appearance:none;
    border:none;
    cursor:pointer;
    width:100%;
    padding:13px 16px;
    border-radius:9px;
    background:linear-gradient(135deg, var(--flame), #FF8A3D);
    color:#0A0C10;
    font-family:'Rajdhani', sans-serif;
    font-weight:700;
    font-size:14.5px;
    letter-spacing:0.06em;
    text-transform:uppercase;
    margin-top:4px;
    transition:transform .15s ease, box-shadow .15s ease, filter .15s ease;
    box-shadow:0 6px 20px rgba(255,94,26,0.25);
  }
  button.fire:hover{ transform:translateY(-1px); filter:brightness(1.08); box-shadow:0 8px 26px rgba(255,94,26,0.4); }
  button.fire:active{ transform:translateY(0px) scale(0.99); }
  button.fire:disabled{ opacity:0.55; cursor:not-allowed; transform:none; }

  .console{
    margin-top:16px;
    background:rgba(0,0,0,0.5);
    border:1px solid rgba(255,255,255,0.08);
    border-radius:9px;
    padding:14px 16px;
    font-size:12px;
    line-height:1.7;
    max-height:260px;
    overflow:auto;
    white-space:pre-wrap;
    word-break:break-word;
    color:#B9F5D8;
    display:none;
  }
  .console.show{ display:block; animation:console-in .35s ease; }
  @keyframes console-in{
    from{ opacity:0; transform:translateY(-6px); }
    to{ opacity:1; transform:translateY(0); }
  }
  .typing-line{
    color:var(--cyan);
    animation:flicker 1.2s infinite;
  }
  @keyframes flicker{
    0%, 100%{ opacity:1; }
    50%{ opacity:0.7; }
  }
  .cursor-blink::after{
    content:'|';
    animation:blink 0.8s steps(1) infinite;
    color:var(--flame);
  }
  @keyframes blink{
    50%{ opacity:0; }
  }
  .console .status-line{
    color:var(--dim);
    display:flex;
    gap:8px;
    margin-bottom:8px;
    align-items:center;
  }
  .dot{ width:7px; height:7px; border-radius:50%; background:var(--dim); flex:none; }
  .dot.ok{ background:var(--ok); box-shadow:0 0 8px var(--ok); }
  .dot.err{ background:var(--danger); box-shadow:0 0 8px var(--danger); }
  .dot.pending{ background:var(--flame); box-shadow:0 0 8px var(--flame); animation:pulse 1s infinite; }
  @keyframes pulse{ 50%{opacity:0.35;} }

  footer{
    text-align:center;
    color:var(--dim);
    font-size:11px;
    padding-bottom:40px;
    letter-spacing:0.08em;
    position:relative;
  }
  .divider{
    height:1px;
    background:linear-gradient(90deg, transparent, var(--panel-border), transparent);
    margin:6px 0 2px;
  }
  .credit{
    position:fixed;
    bottom:16px;
    left:16px;
    z-index:10;
    font-family:'Rajdhani', sans-serif;
    font-size:16px;
    font-weight:700;
    letter-spacing:0.22em;
    text-transform:uppercase;
    color:#9AA3B6;
    text-shadow:
      0 1px 0 #6b7280,
      0 2px 0 #5a6270,
      0 3px 0 #4a5160,
      0 4px 0 #3a4150,
      0 5px 0 #2a3140,
      0 6px 8px rgba(0,0,0,0.65),
      0 0 22px rgba(255,94,26,0.30);
    opacity:0.95;
    user-select:none;
    pointer-events:none;
    animation:float-credit 4s ease-in-out infinite;
  }
  @keyframes float-credit{
    0%, 100%{ transform:translateY(0) rotateX(0deg); }
    50%{ transform:translateY(-3px) rotateX(4deg); }
  }
</style>
</head>
<body>
<div class="scanlines"></div>

<header>
  <div class="eyebrow">FX // EMOTE CONTROL LAYER</div>
  <h1>FX HI <span>EMOTE EQUIP</span></h1>
</header>

<main>

  <!-- MODE 01 -->
  <section class="panel" id="panel-jwt">
    <div class="panel-head">
      <span class="mode-tag">MODE 01</span>
      <h2>Direct JWT</h2>
    </div>
    <p class="panel-desc">JWT ব্যবহার করো</p>
    <div class="field">
      <label for="jwt-input">JWT Token</label>
      <input type="text" id="jwt-input" placeholder="eyJhbGciOi...">
    </div>
    <button class="fire" onclick="fireRequest('jwt')">Send Emote</button>
    <div class="console" id="console-jwt"></div>
  </section>

  <!-- MODE 02 -->
  <section class="panel" id="panel-uid">
    <div class="panel-head">
      <span class="mode-tag">MODE 02</span>
      <h2>Guest Login</h2>
    </div>
    <p class="panel-desc">UID + password TCP BOT এর জন্য.</p>
    <div class="row">
      <div class="field">
        <label for="uid-input">UID</label>
        <input type="text" id="uid-input" placeholder="123456789">
      </div>
      <div class="field">
        <label for="pass-input">Password</label>
        <input type="password" id="pass-input" placeholder="********">
      </div>
    </div>
    <button class="fire" onclick="fireRequest('uid')">Login &amp; Send</button>
    <div class="console" id="console-uid"></div>
  </section>

  <!-- MODE 03 -->
  <section class="panel" id="panel-token">
    <div class="panel-head">
      <span class="mode-tag">MODE 03</span>
      <h2>Access Token</h2>
    </div>
    <p class="panel-desc">ACCESS TOKEN এর এইটা কেউ ব্যবহার কইরো না । এইটা FIX করা হয়নি .</p>
    <div class="field">
      <label for="token-input">Access Token</label>
      <input type="text" id="token-input" placeholder="paste access_token">
    </div>
    <button class="fire" onclick="fireRequest('token')">Inspect &amp; Send</button>
    <div class="console" id="console-token"></div>
  </section>

</main>

<footer>
  FX FuHx HI EMOTE EQUIP
  <div class="credit">CREDIT: RIZER</div>
</footer>

<script>
const API_BASE = "";
const CODE_FRAGMENTS = [
  "init_session(region_map)...",
  "resolving auth chain -> garena.oauth",
  "packing protobuf fields [0x08,0x1a,0x22]",
  "AES-CBC pad/encrypt payload...",
  "handshake: ReleaseVersion OB54",
  "dispatch -> /ChooseEmote",
  "awaiting server ack...",
  "verifying region server map",
  "buffer flush: 0x00 0xFA 0x3C",
  "token inspect: open_id resolved"
];

function randomChar(){
  const chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789{}[]<>#$%";
  return chars[Math.floor(Math.random()*chars.length)];
}

function scrambleText(len){
  let s = '';
  for(let i=0;i<len;i++) s += randomChar();
  return s;
}

function setStatus(consoleEl, kind, text){
  const dotClass = kind === 'ok' ? 'ok' : (kind === 'err' ? 'err' : 'pending');
  const existing = consoleEl.querySelector('.status-line');
  if(existing){
    existing.innerHTML = `<span class="dot ${dotClass}"></span>${text}`;
  } else {
    const line = document.createElement('div');
    line.className = 'status-line';
    line.innerHTML = `<span class="dot ${dotClass}"></span>${text}`;
    consoleEl.prepend(line);
  }
}

function runTypingAnimation(consoleEl, durationMs){
  return new Promise(resolve => {
    consoleEl.innerHTML = `<div class="status-line"><span class="dot pending"></span>Building request...</div><div class="typing-block"></div>`;
    const block = consoleEl.querySelector('.typing-block');
    const start = Date.now();
    let lineIndex = 0;

    const interval = setInterval(() => {
      const elapsed = Date.now() - start;
      const fragment = CODE_FRAGMENTS[lineIndex % CODE_FRAGMENTS.length];
      const scrambled = scrambleText(Math.max(6, Math.min(fragment.length, Math.floor(Math.random()*fragment.length)+4)));
      block.innerHTML = `<span class="typing-line">&gt; ${fragment.slice(0, Math.ceil((elapsed%700)/700*fragment.length))}${scrambled}</span><span class="cursor-blink"></span>`;
      lineIndex++;
      if(elapsed >= durationMs){
        clearInterval(interval);
        resolve();
      }
    }, 90);
  });
}

async function fireRequest(mode){
  const btn = document.querySelector(`#panel-${mode} button.fire`);
  const consoleEl = document.getElementById(`console-${mode}`);
  consoleEl.classList.add('show');
  consoleEl.innerHTML = `<div class="status-line"><span class="dot pending"></span>Building request...</div>`;

  const params = new URLSearchParams();
  params.set('emote_enquip', '1');

  if(mode === 'jwt'){
    const jwt = document.getElementById('jwt-input').value.trim();
    if(!jwt){ setStatus(consoleEl, 'err', 'JWT token required.'); return; }
    params.set('jwt_token', jwt);
  } else if(mode === 'uid'){
    const uid = document.getElementById('uid-input').value.trim();
    const pass = document.getElementById('pass-input').value.trim();
    if(!uid || !pass){ setStatus(consoleEl, 'err', 'UID and password both required.'); return; }
    params.set('uid', uid);
    params.set('password', pass);
  } else if(mode === 'token'){
    const token = document.getElementById('token-input').value.trim();
    if(!token){ setStatus(consoleEl, 'err', 'Access token required.'); return; }
    params.set('access_token', token);
  }

  btn.disabled = true;

  const fetchPromise = (async () => {
    try{
      const r = await fetch(`${API_BASE}/rizer?${params.toString()}`, { method:'GET' });
      const d = await r.json().catch(() => ({}));
      return { ok: true, status: r.status, data: d };
    } catch(err){
      return { ok: false, status: 0, error: err.message };
    }
  })();

  const [_, result] = await Promise.all([
    runTypingAnimation(consoleEl, 3000),
    fetchPromise
  ]);

  if(result.ok){
    const data = result.data;
    if(data && data.success !== false){
      setStatus(consoleEl, 'ok', `HTTP ${result.status} - success`);
    } else {
      setStatus(consoleEl, 'err', `HTTP ${result.status} - ${(data && (data.error || data.detail)) || 'request failed'}`);
    }
    const pre = document.createElement('pre');
    pre.style.marginTop = '6px';
    pre.textContent = JSON.stringify(data, null, 2);
    consoleEl.appendChild(pre);
  } else {
    setStatus(consoleEl, 'err', `Network error: ${result.error}`);
  }

  btn.disabled = false;
}
</script>

</body>
</html>
"""


# =====================================================================
# ROUTES
# =====================================================================

@app.route('/', methods=['GET'])
def index():
    """Serve the embedded HTML panel."""
    return render_template_string(INDEX_HTML)


@app.route('/rizer', methods=['GET'])
def rizer_endpoint():
    if request.args.get('emote_enquip') is None:
        return jsonify({
            "error": "Missing 'emote_enquip' parameter",
        }), 400

    jwt_token = request.args.get('jwt_token')
    if jwt_token:
        return perform_emote_flow(jwt_token)

    uid = request.args.get('uid')
    password = request.args.get('password')
    if uid and password:
        open_id, access_token, error = generate_access_token(uid, password)
        if error:
            return jsonify({
                "success": False,
                "error": f"Authentication failed: {error}",
            }), 401
        login_result = major_login_with_retry(open_id, access_token)
        if not login_result:
            return jsonify({
                "success": False,
                "error": "MajorLogin failed after all platform attempts",
            }), 500
        jwt = login_result["token"]
        emote_response = perform_emote_flow(jwt)
        data = emote_response.get_json()
        data["jwt_token"] = jwt
        data["account_uid"] = login_result["account_uid"]
        data["login_region"] = login_result["region"]
        data["platform_type_used"] = login_result.get("platform_type_used")
        return jsonify(data)

    access_token = request.args.get('access_token')
    if access_token:
        open_id, inspect_error = inspect_token(access_token)
        if inspect_error:
            return jsonify({
                "success": False,
                "error": f"Token inspect failed: {inspect_error}",
            }), 400
        login_result = major_login_with_retry(open_id, access_token)
        if not login_result:
            return jsonify({
                "success": False,
                "error": "MajorLogin failed after all platform attempts",
            }), 500
        jwt = login_result["token"]
        emote_response = perform_emote_flow(jwt)
        data = emote_response.get_json()
        data["jwt_token"] = jwt
        data["account_uid"] = login_result["account_uid"]
        data["login_region"] = login_result["region"]
        data["platform_type_used"] = login_result.get("platform_type_used")
        return jsonify(data)

    return jsonify({
        "error": "Missing parameters. Provide jwt_token, uid+password, or access_token.",
    }), 400


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5050, debug=False)
