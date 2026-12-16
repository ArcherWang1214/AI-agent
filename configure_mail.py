"""Configure current Windows user's local SMTP secret. No CLI password arguments."""
import getpass
import re
import smtplib
import ssl
import webbrowser
from skills import PRIVATE
from vault import protect

def configure():
    PRIVATE.mkdir(exist_ok=True)
    path = PRIVATE/'mail.txt'
    address = input('发件和收件共用的 QQ 邮箱（回车保留当前账号） > ').strip()
    if not address and path.exists():
        address = path.read_text().strip()
    if not re.fullmatch(r'[\w.-]+@qq\.com',address):
        raise ValueError('请输入完整的 QQ 邮箱地址')
    password = getpass.getpass('请粘贴 SMTP 授权码，输入时不会显示 > ').strip()
    with smtplib.SMTP_SSL('smtp.qq.com',465,timeout=25,context=ssl.create_default_context()) as smtp:
        smtp.login(address,password)
    sealed = protect(password.encode())
    if protect(sealed,True).decode()!=password:
        raise RuntimeError('Windows 本机加密失败')
    (PRIVATE/'qq.dpapi').write_bytes(sealed)
    path.write_text(address)
    print('本机验证成功。云端请在浏览器更新 QQ_SMTP_CODE，若更换邮箱还需更新 QQ_EMAIL。')
    webbrowser.open('https://github.com/ArcherWang1214/AI-agent/settings/secrets/actions')

if __name__=='__main__':
    try:
        configure()
    except Exception as exc:
        print('设置失败，未完成更新。', type(exc).__name__)
        raise SystemExit(1)
