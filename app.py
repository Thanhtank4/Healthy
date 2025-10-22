"""
Website Tư Vấn Sức Khỏe với AI
Sử dụng Flask và thuật toán rule-based để phân tích triệu chứng
"""

from flask import Flask, render_template, request, jsonify
import json
import re
from collections import Counter

app = Flask(__name__)

# Hàm load dữ liệu từ file JSON
def load_health_data():
    """
    Load dữ liệu triệu chứng và tư vấn từ file JSON
    Returns: dictionary chứa dữ liệu bệnh
    """
    try:
        with open('health_data.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        # Nếu file không tồn tại, trả về dữ liệu mẫu
        return get_default_health_data()

def get_default_health_data():
    """
    Dữ liệu mẫu về các bệnh phổ biến và triệu chứng
    """
    return {
        "diseases": [
            {
                "name": "Cảm lạnh thông thường",
                "symptoms": ["ho", "sổ mũi", "đau họng", "hắt hơi", "nghẹt mũi", "mệt mỏi nhẹ"],
                "advice": "Nghỉ ngơi đầy đủ, uống nhiều nước ấm (trà gừng, mật ong), dùng thuốc giảm đau nếu cần. Nếu triệu chứng kéo dài quá 7 ngày, hãy gặp bác sĩ.",
                "severity": "Nhẹ",
                "should_see_doctor": False
            },
            {
                "name": "Cúm (Influenza)",
                "symptoms": ["sốt cao", "đau đầu", "đau cơ", "mệt mỏi", "ho", "đau họng", "ớn lạnh"],
                "advice": "Nghỉ ngơi tuyệt đối, uống nhiều nước, có thể dùng thuốc hạ sốt. NÊN gặp bác sĩ để được kê thuốc kháng virus nếu trong 48h đầu.",
                "severity": "Trung bình",
                "should_see_doctor": True
            },
            {
                "name": "Viêm họng",
                "symptoms": ["đau họng", "khó nuốt", "sưng họng", "sốt nhẹ", "đau khi nói"],
                "advice": "Súc miệng nước muối ấm, uống nước ấm, tránh đồ lạnh. Nếu đau kéo dài hoặc sốt cao, cần gặp bác sĩ để kiểm tra.",
                "severity": "Nhẹ đến Trung bình",
                "should_see_doctor": False
            },
            {
                "name": "Đau dạ dày",
                "symptoms": ["đau bụng trên", "buồn nôn", "ợ hơi", "ợ chua", "đầy bụng", "khó tiêu"],
                "advice": "Ăn nhẹ nhàng, tránh đồ cay nóng, không ăn quá no. Có thể dùng thuốc kháng acid. Nếu đau dữ dội hoặc kéo dài, hãy gặp bác sĩ.",
                "severity": "Nhẹ đến Trung bình",
                "should_see_doctor": False
            },
            {
                "name": "Đau đầu Migraine",
                "symptoms": ["đau đầu dữ dội", "buồn nôn", "nhạy cảm với ánh sáng", "nhạy cảm với tiếng ồn", "đau một bên đầu"],
                "advice": "Nghỉ ngơi trong phòng tối, yên tĩnh. Dùng thuốc giảm đau theo chỉ định. Nếu migraine thường xuyên, cần gặp bác sĩ để được điều trị dài hạn.",
                "severity": "Trung bình đến Nặng",
                "should_see_doctor": True
            },
            {
                "name": "Viêm đường hô hấp",
                "symptoms": ["ho có đờm", "khó thở", "thở khò khè", "đau ngực khi ho", "sốt"],
                "advice": "Uống nhiều nước, hít hơi nước ấm, nghỉ ngơi. NÊN gặp bác sĩ để được khám và kê thuốc kháng sinh nếu cần.",
                "severity": "Trung bình",
                "should_see_doctor": True
            },
            {
                "name": "Dị ứng",
                "symptoms": ["hắt hơi", "ngứa mắt", "chảy nước mũi", "ngứa da", "phát ban", "sưng"],
                "advice": "Tránh xa tác nhân gây dị ứng, có thể dùng thuốc kháng histamine. Nếu dị ứng nghiêm trọng (khó thở, sưng mặt), CẦN gặp bác sĩ NGAY.",
                "severity": "Nhẹ đến Nghiêm trọng",
                "should_see_doctor": False
            },
            {
                "name": "Rối loạn tiêu hóa",
                "symptoms": ["tiêu chảy", "đau bụng", "buồn nôn", "mất nước", "đi ngoài nhiều lần"],
                "advice": "Uống nhiều nước, dung dịch bù điện giải, ăn nhẹ (cháo, cơm trắng). Nếu tiêu chảy kéo dài hoặc có máu, hãy gặp bác sĩ.",
                "severity": "Nhẹ đến Trung bình",
                "should_see_doctor": False
            }
        ]
    }

def preprocess_text(text):
    """
    Tiền xử lý văn bản: chuyển chữ thường, loại bỏ ký tự đặc biệt
    Args:
        text: chuỗi văn bản cần xử lý
    Returns:
        chuỗi đã được xử lý
    """
    text = text.lower()
    # Loại bỏ dấu câu và ký tự đặc biệt
    text = re.sub(r'[^\w\s]', ' ', text)
    return text

def extract_keywords(text):
    """
    Trích xuất từ khóa từ mô tả triệu chứng
    Args:
        text: mô tả triệu chứng của người dùng
    Returns:
        list các từ khóa quan trọng
    """
    # Danh sách từ dừng (stop words) tiếng Việt
    stop_words = [
        'tôi', 'bị', 'có', 'của', 'và', 'là', 'đang', 'rất', 'được', 
        'một', 'này', 'đã', 'với', 'trong', 'cho', 'nay', 'ngày', 'từ'
    ]
    
    text = preprocess_text(text)
    words = text.split()
    
    # Loại bỏ stop words
    keywords = [word for word in words if word not in stop_words and len(word) > 2]
    return keywords

def calculate_match_score(user_keywords, disease_symptoms):
    """
    Tính điểm phù hợp giữa triệu chứng người dùng và bệnh
    THUẬT TOÁN: Rule-based với tính điểm
    
    Args:
        user_keywords: list từ khóa từ mô tả người dùng
        disease_symptoms: list triệu chứng của bệnh
    Returns:
        tuple (điểm số, số triệu chứng khớp, tổng triệu chứng)
    """
    matched_count = 0
    
    # Chuyển triệu chứng bệnh thành từ khóa
    disease_keywords = []
    for symptom in disease_symptoms:
        disease_keywords.extend(preprocess_text(symptom).split())
    
    # Đếm số lần từ khóa xuất hiện
    for keyword in user_keywords:
        if keyword in disease_keywords:
            matched_count += 1
    
    # Tính điểm phần trăm
    if len(disease_keywords) > 0:
        score = (matched_count / len(disease_keywords)) * 100
    else:
        score = 0
    
    return score, matched_count, len(disease_symptoms)

def analyze_symptoms(description):
    """
    HÀM CHÍNH: Phân tích triệu chứng và đưa ra tư vấn
    
    THUẬT TOÁN:
    1. Trích xuất từ khóa từ mô tả
    2. So sánh với từng bệnh trong database
    3. Tính điểm phù hợp cho mỗi bệnh
    4. Sắp xếp theo điểm giảm dần
    5. Trả về top 3 kết quả có điểm cao nhất
    
    Args:
        description: mô tả triệu chứng từ người dùng
    Returns:
        dict chứa kết quả phân tích và tư vấn
    """
    # Load dữ liệu
    health_data = load_health_data()
    
    # Trích xuất từ khóa
    user_keywords = extract_keywords(description)
    
    if not user_keywords:
        return {
            "success": False,
            "message": "Vui lòng mô tả triệu chứng của bạn chi tiết hơn."
        }
    
    # Phân tích từng bệnh
    results = []
    for disease in health_data['diseases']:
        score, matched, total = calculate_match_score(
            user_keywords, 
            disease['symptoms']
        )
        
        if score > 0:  # Chỉ lấy các bệnh có điểm > 0
            results.append({
                "disease": disease['name'],
                "confidence": round(score, 2),
                "matched_symptoms": matched,
                "total_symptoms": total,
                "advice": disease['advice'],
                "severity": disease['severity'],
                "should_see_doctor": disease['should_see_doctor']
            })
    
    # Sắp xếp theo điểm giảm dần
    results.sort(key=lambda x: x['confidence'], reverse=True)
    
    # Lấy top 3 kết quả
    top_results = results[:3]
    
    if not top_results:
        return {
            "success": False,
            "message": "Không tìm thấy bệnh phù hợp với triệu chứng. Vui lòng mô tả chi tiết hơn hoặc gặp bác sĩ."
        }
    
    return {
        "success": True,
        "keywords_found": user_keywords,
        "results": top_results,
        "primary_diagnosis": top_results[0]
    }

# Route trang chủ
@app.route('/')
def index():
    return render_template('index.html')

# API endpoint để phân tích triệu chứng
@app.route('/analyze', methods=['POST'])
def analyze():
    """
    API endpoint nhận mô tả triệu chứng và trả về kết quả phân tích
    """
    data = request.get_json()
    description = data.get('symptoms', '')
    
    if not description or len(description.strip()) < 5:
        return jsonify({
            "success": False,
            "message": "Vui lòng mô tả triệu chứng của bạn (ít nhất 5 ký tự)."
        })
    result = analyze_symptoms(description)
    return jsonify(result)

if __name__ == '__main__':
    try:
        with open('health_data.json', 'r', encoding='utf-8') as f:
            pass
    except FileNotFoundError:
        with open('health_data.json', 'w', encoding='utf-8') as f:
            json.dump(get_default_health_data(), f, ensure_ascii=False, indent=2)
        print("✓ Đã tạo file health_data.json")
    
    print("🏥 Server đang chạy tại http://127.0.0.1:5000")
    print("📝 Bạn có thể chỉnh sửa dữ liệu trong file health_data.json")
    app.run(debug=True)