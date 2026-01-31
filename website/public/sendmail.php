<?php
header('Content-Type: application/json; charset=UTF-8');

$data = json_decode(file_get_contents('php://input'), true);

if ($data) {
    $name = strip_tags(trim($data['name']));
    $org = strip_tags(trim($data['organization']));
    $phone = strip_tags(trim($data['phone']));
    $email = filter_var(trim($data['email']), FILTER_SANITIZE_EMAIL);
    $message = strip_tags(trim($data['message']));

    $to = "iam@mustafaozbek.com";
    $from = "iam@mustafaozbek.com";

    $subject = "=?UTF-8?B?" . base64_encode("Yeni İletişim: $name") . "?=";

    // Premium HTML Email Template
    $html_content = "
    <!DOCTYPE html>
    <html lang='tr'>
    <head>
        <meta charset='UTF-8'>
        <style>
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #020617; color: #f8fafc; margin: 0; padding: 20px; }
            .container { max-width: 600px; margin: 0 auto; background: #0f172a; border-radius: 24px; border: 1px solid rgba(255,255,255,0.1); overflow: hidden; box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5); }
            .header { background: linear-gradient(135deg, #0ea5e9, #4f46e5); padding: 40px 20px; text-align: center; }
            .header h1 { color: white; margin: 0; font-size: 28px; font-weight: 800; letter-spacing: -1px; }
            .content { padding: 40px; }
            .section { margin-bottom: 24px; }
            .label { color: #94a3b8; font-size: 11px; text-transform: uppercase; font-weight: 700; margin-bottom: 8px; letter-spacing: 1.5px; }
            .value { color: #f8fafc; font-size: 15px; background: rgba(255,255,255,0.03); padding: 14px 18px; border-radius: 14px; border: 1px solid rgba(255,255,255,0.05); }
            .message-box { min-height: 80px; line-height: 1.6; white-space: pre-wrap; }
            .footer { padding: 25px; text-align: center; font-size: 12px; color: #475569; border-top: 1px solid rgba(255,255,255,0.05); background: rgba(0,0,0,0.2); }
            .accent { color: #38bdf8; font-weight: 600; }
        </style>
    </head>
    <body>
        <div class='container'>
            <div class='header'>
                <h1>BelediyeAsistanı</h1>
                <div style='font-size: 14px; color: rgba(255,255,255,0.8); margin-top: 8px;'>Yeni İletişim Formu Mesajı</div>
            </div>
            <div class='content'>
                <div class='section'>
                    <div class='label'>Gönderen Bilgileri</div>
                    <div class='value'><span class='accent'>$name</span> ($org)</div>
                </div>
                <div class='section'>
                    <div class='label'>İrtibat</div>
                    <div class='value'>$phone — $email</div>
                </div>
                <div class='section'>
                    <div class='label'>Mesaj İçeriği</div>
                    <div class='value message-box'>$message</div>
                </div>
            </div>
            <div class='footer'>
                Bu e-posta <b>belediyeasistani.com</b> üzerindeki iletişim formu aracılığıyla gönderilmiştir.<br>
                © 2026 BelediyeAsistanı. Tüm hakları saklıdır.
            </div>
        </div>
    </body>
    </html>";

    $headers = "MIME-Version: 1.0\r\n";
    $headers .= "Content-Type: text/html; charset=UTF-8\r\n";
    $headers .= "From: BelediyeAsistani <$from>\r\n";
    $headers .= "Reply-To: $email\r\n";
    $headers .= "X-Mailer: PHP/" . phpversion();

    if (mail($to, $subject, $html_content, $headers, "-f $from")) {
        echo json_encode(["status" => "success", "message" => "Mesaj iletildi"], JSON_UNESCAPED_UNICODE);
    } else {
        http_response_code(500);
        echo json_encode(["status" => "error", "message" => "Hata oluştu"], JSON_UNESCAPED_UNICODE);
    }
} else {
    http_response_code(403);
    echo json_encode(["status" => "error", "message" => "Yetkisiz erişim"], JSON_UNESCAPED_UNICODE);
}
?>