# Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
# Copyright (C) 2026 Shriradhakrishnasharnam Informatics
# Founder: B. R. Shriradhakrishnasharnam
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Hindi (hi) and Classical Sanskrit (sa) localization for all 29 study guides,
12 A4 cheat sheets, and 463 mnemonics across Physics, Botany, and Computer Science."""

import re
import unicodedata
from typing import Dict, List, Tuple

from .stem_templates import translate_prose_safe
from .terms import DOMAINS, translate_domain, translate_subtopic, translate_unit_code

_DEV_RE = re.compile(r"[\u0900-\u097F]")


def _nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


# ---------------------------------------------------------------------------
# 1. STUDY GUIDES (29 guides: Physics 9, Botany 10, CS 10)
# ---------------------------------------------------------------------------
GUIDE_SUMMARIES: Dict[str, Tuple[str, str]] = {
    # Physics
    "phy-guide-u1": (
        "सदिश कलन, हर्मिटियन/एकात्मक बीजगणित, कॉशी अवशेष, लेजेंड्रे/हर्मिट/लागेर फलन, रूपांतरण तथा $SU(2)/SO(3)$।",
        "सदिश-कलनम्, हर्मिटियन्/एकात्मक-बीजगणितम्, कॉशी-अवशेषाः, लेजेण्ड्रे/हर्मिट्/लागेर्-फलनानि, रूपान्तरणानि, $SU(2)/SO(3)$ च।",
    ),
    "phy-guide-u2": (
        "लैग्रांजियन/हैमिल्टोनियन रूपवाद, चक्रीय निर्देशांक, केंद्रीय बल, प्रसामान्य विधाएँ, विहित रूपांतरण एवं विशेष आपेक्षिकता।",
        "लैग्रांजियन्/हैमिल्टोनियन्-वादः, चक्रीय-निर्देशाङ्काः, केन्द्रीय-बलानि, प्रसामान्य-विधाः, विहित-रूपान्तरणानि, विशेष-आपेक्षिकता च।",
    ),
    "phy-guide-u3": (
        "मैक्सवेल समीकरण, प्रतिबिम्ब विधि, फ्रेनेल परावर्तन, तरंगपथक, त्वचा गहराई, विकिरण तथा सहपरिवर्ती क्षेत्र प्रदिश।",
        "मैक्सवेल-समीकरणानि, प्रतिबिम्ब-विधिः, फ्रेनेल्-परावर्तनम्, तरङ्गपथकाः, त्वचा-गभीरता, विकिरणं, सहपरिवर्ती-क्षेत्र-प्रदिशश्च।",
    ),
    "phy-guide-u4": (
        "श्रोडिंगर कूप, सीढ़ी संकारक, हाइड्रोजन परमाणु, कोणीय संवेग युग्मन, क्षोभ/WKB/विचरण, प्रकीर्णन एवं डिराक आव्यूह।",
        "श्रोडिंगर्-कूपः, सोपान-संकारकाः, हाइड्रोजन्-परमाणुः, कोणीय-संवेग-युग्मनम्, क्षोभ-WKB-विचरणविधयः, प्रकीर्णनं, डिराक-आव्यूहाश्च।",
    ),
    "phy-guide-u5": (
        "ऊष्मागतिक विभव, मैक्सवेल संबंध, प्रावस्था संक्रमण, समुच्चय, क्वांटम सांख्यिकी (BE/FD), आइजिंग मॉडल एवं यादृच्छिक चाल।",
        "ऊष्मागतिक-विभवाः, मैक्सवेल-सम्बन्धाः, प्रावस्था-संक्रमणानि, समुच्चयाः, क्वाण्टम-सांख्यिकी (BE/FD), आइजिङ्ग्-प्रतिरूपं, यादृच्छिक-गमनञ्च।",
    ),
    "phy-guide-u6": (
        "अर्धचालक, BJT/MOSFET, ऑप-ऐम्प, K-मैप, फ्लिप-फ्लॉप, 555 टाइमर, ADC/DAC, 8085, लॉक-इन प्रवर्धक एवं त्रुटि प्रसार।",
        "अर्धचालकाः, BJT/MOSFET, ऑप-ऐम्प, K-मानचित्रम्, फ्लिप्-फ्लॉप, 555 समयगणकः, ADC/DAC, 8085, त्रुटि-प्रसारश्च।",
    ),
    "phy-guide-u7": (
        "LS/jj युग्मन, हुंड नियम, ज़ीमान/पाश्चन-बैक, मोज़ले X-किरण नियम, घूर्णी/कांपनिक/रमन स्पेक्ट्रम एवं लेसर।",
        "LS/jj युग्मनम्, हुण्ड्-नियमाः, जीमान्/पाश्चनबैक, मोज़ले-X-किरण-नियमः, घूर्णन-कम्पन-रमन-वर्णपटाः, लेसरश्च।",
    ),
    "phy-guide-u8": (
        "ब्रेवे जालक, मिलर सूचकांक, ब्रैग/संरचना कारक, फोनॉन, डिबाई $T^3$, प्रभावी द्रव्यमान, हॉल प्रभाव, क्यूरी-वाइस एवं BCS।",
        "ब्रेवे-जालकम्, मिलर-सूचकाङ्काः, ब्रैग-संरचना-कारकाः, फोनॉनाः, डिबाई $T^3$, प्रभावी-द्रव्यमानम्, हॉल-प्रभावः, क्यूरी-वाइस, BCS च।",
    ),
    "phy-guide-u9": (
        "SEMF, कोश मॉडल जादुई संख्याएँ, $\\alpha/\\beta/\\gamma$ क्षय, Q-मान, संसूचक, क्वार्क एवं मानक मॉडल संरक्षण नियम।",
        "SEMF, कोश-प्रतिरूप-माया-संख्याः, $\\alpha/\\beta/\\gamma$ क्षयाः, Q-मानानि, संसूचकाः, क्वार्काः, मानक-प्रतिरूप-संरक्षण-नियमाश्च।",
    ),
    # Botany
    "bot-guide-u1": (
        "ICN नियम, बेंथम-हुकर से APG IV, आण्विक बारकोड (*rbcL*, *matK*, *ITS*) एवं 15 प्रमुख आवृतबीजी कुल।",
        "ICN नियमाः, बेन्थम्-हुकर् तः APG IV पर्यन्तम्, आण्विक-बारकोडाः (*rbcL*, *matK*, *ITS*), १५ प्रमुख-आवृतबीजी-कुलानि च।",
    ),
    "bot-guide-u2": (
        "फ्रिट्श शैवाल वर्ग, कवक वर्ग, ब्रायोफाइट उद्विकास, टेरिडोफाइट रंभ क्रम एवं अनावृतबीजी पादप।",
        "फ्रिट्श-शैवाल-वर्गाः, कवक-वर्गाः, ब्रायोफाइट्-उद्विकासः, टेरिडोफाइट्-रम्भक्रमः, अनावृतबीजिनश्च।",
    ),
    "bot-guide-u3": (
        "SAM/RAM CLV3-WUS, ABCDE पुष्पीय मॉडल, असामान्य द्वितीयक वृद्धि, 10 भ्रूणकोश प्रकार एवं भ्रूणपोष/असंगजनन।",
        "SAM/RAM CLV3-WUS, ABCDE पुष्प-प्रतिरूपम्, असामान्य-द्वितीयक-वृद्धिः, १० भ्रूणकोश-प्रकाराः, भ्रूणपोषः असङ्गजननञ्च।",
    ),
    "bot-guide-u4": (
        "जल विभव, खनिज गतिशीलता, C3/C4/CAM प्रकाश संश्लेषण, नाइट्रोजन स्थिरीकरण, पादप हार्मोन एवं प्रकाश-आकारिकी।",
        "जल-विभवः, खनिज-गतिशीलता, C3/C4/CAM प्रकाश-संश्लेषणम्, नाइट्रोजन्-स्थिरीकरणम्, पादप-हार्मोनाः प्रकाश-आकारिकी च।",
    ),
    "bot-guide-u5": (
        "माइकेलिस-मेंटेन एवं लाइनवीवर-बर्क बलगतिकी, एन्ज़ाइम संदमन, ग्लाइऑक्सिलेट चक्र, टर्पीन, फीनोलिक एवं ऐल्कैलॉइड।",
        "माइकेलिस्-मेण्टेन् तथा लाइनवीवर्-बर्क्-बलगतिकी, एन्जाइम-संदमनम्, ग्लाइऑक्सिलेट्-चक्रम्, टर्पीन्-फीनोलिक्-ऐल्कैलॉइडाश्च।",
    ),
    "bot-guide-u6": (
        "पादप RNA Pol I–V, कोशिकांग जीनोम, कोशिका भित्ति CesA, प्लास्मोडेस्मेटा, RdDM (CG/CHG/CHH), miRNA एवं CRISPR-Cas9।",
        "पादप-RNA Pol I–V, कोशिकाङ्ग-जीनोमः, कोशिकाभित्तिः CesA, प्लास्मोडेस्मेटा, RdDM (CG/CHG/CHH), miRNA, CRISPR-Cas9 च।",
    ),
    "bot-guide-u7": (
        "प्रबलता अनुपात, 3-बिन्दु सहलग्नता मानचित्रण, व्यतिकरण/CoC, कोशिकाद्रव्यी वंशागति, बहुगुणिता एवं हार्डी-वाइनबर्ग।",
        "प्रबलता-अनुपाताः, त्रिबिन्दु-सहलग्नता-मानचित्रणम्, व्यतिकरणम्/CoC, कोशिकाद्रव्यी-वंशागतिः, बहुगुणिता, हार्डी-वाइनबर्गश्च।",
    ),
    "bot-guide-u8": (
        "MS माध्यम, स्कूग-मिलर ऑक्सिन:साइटोकाइनिन अनुपात, *Agrobacterium* Ti *vir* जीन, GM फसलें एवं RFLP/RAPD/SSR/AFLP/SNP।",
        "MS माध्यमम्, स्कूग-मिलर्-अनुपातः, *Agrobacterium* Ti *vir* जीनाः, GM शस्यानि, RFLP/RAPD/SSR/AFLP/SNP च।",
    ),
    "bot-guide-u9": (
        "रोग त्रिकोण, PTI/ETI/SAR प्रतिरक्षा, प्रमुख फसल रोगकारक, जैव नियंत्रण, वाइरॉइड एवं फाइटोप्लाज़्मा।",
        "रोग-त्रिकोणम्, PTI/ETI/SAR प्रतिरक्षा, प्रमुख-शस्य-रोगकारकाः, जैवनियन्त्रणम्, वाइरॉइडाः फाइटोप्लाज़्मा च।",
    ),
    "bot-guide-u10": (
        "लिंडमैन 10% नियम, GPP/NPP, अनुक्रमण, r/K चयन, भारत के 4 हॉटस्पॉट, IUCN श्रेणियाँ, वाविलोव केंद्र एवं आर्थिक वनस्पतिविज्ञान।",
        "लिण्डमैन-१०%-नियमः, GPP/NPP, अनुक्रमणम्, r/K चयनम्, भारतस्य ४ हॉटस्पॉट-स्थानानि, IUCN श्रेण्यः, वाविलोव-केन्द्राणि च।",
    ),
    # CS
    "cs-guide-u1": (
        "तर्कशास्त्र, समुच्चय, संबंध, कपोत-कोष्ठक, यूलर समतलीय सूत्र, केली वृक्ष, बूलियन बीजगणित एवं LPP/PERT।",
        "तर्कशास्त्रम्, समुच्चयाः, सम्बन्धाः, कपोत-कोष्ठकम्, यूलर-समतलीय-सूत्रम्, केली-वृक्षाः, बूलियन्-बीजगणितं, LPP/PERT च।",
    ),
    "cs-guide-u2": (
        "IEEE-754, 2's पूरक, पाइपलाइन त्वरण, कैश टैग/इंडेक्स/ऑफसेट मैपिंग, EMAT, TLB एवं फ्लिन वर्गीकरण।",
        "IEEE-754, 2's पूरकम्, पाइपलाइन्-त्वरणम्, कैश-मैपिंग्, EMAT, TLB, फ्लिन्-वर्गीकरणञ्च।",
    ),
    "cs-guide-u3": (
        "C/C++/Java OOP, गतिशील प्रेषण, स्कोपिंग, पैरामीटर पासिंग, 2D/3D रूपांतरण, क्लिपिंग एवं Z-बफर।",
        "C/C++/Java OOP, गतिशील-प्रेषणम्, परिधिः, प्राचल-प्रदानम्, 2D/3D रूपान्तरणानि, क्लिपिंग्, Z-बफरश्च।",
    ),
    "cs-guide-u4": (
        "संबंधपरक बीजगणित, SQL, 1NF–5NF/BCNF, B/B+ ट्री कोटि, हैशिंग, 2PL, क्रमबद्धता एवं ARIES।",
        "सम्बन्धपरक-बीजगणितम्, SQL, 1NF–5NF/BCNF, B/B+ वृक्ष-कोटिः, हैशिंग्, 2PL, क्रमबद्धता, ARIES च।",
    ),
    "cs-guide-u5": (
        "CPU अनुसूचन (FCFS/SJF/RR), सेमाफोर, बैंकर गतिरोध, पेजिंग/TLB, पृष्ठ प्रतिस्थापन एवं डिस्क अनुसूचन।",
        "CPU अनुसूचनम् (FCFS/SJF/RR), सेमाफोराः, बैंकर-गतिरोधः, पेजिंग्/TLB, पृष्ठ-प्रतिस्थापनं, डिस्क-अनुसूचनञ्च।",
    ),
    "cs-guide-u6": (
        "एजाइल/वॉटरफॉल/स्पाइरल, संसंजन/युग्मन क्रम, मैककेब साइक्लोमैटिक जटिलता, फंक्शन पॉइंट, COCOMO, परीक्षण एवं CMMI।",
        "एजाइल्/वॉटरफॉल्/स्पाइरल्, संसंजन-युग्मन-क्रमः, मैककेब-साइक्लोमैटिक-जटिलता, FP, COCOMO, परीक्षणं, CMMI च।",
    ),
    "cs-guide-u7": (
        "अनंतस्पर्शी, मास्टर प्रमेय, AVL/RB/हीप, छँटाई जटिलता, लोभी, DP, डाइज्कस्ट्रा/बेलमैन-फोर्ड, KMP एवं NP-पूर्णता।",
        "अनन्तस्पर्शी-विश्लेषणम्, मास्टर-प्रमेयः, AVL/RB/हीपाः, लोभी-पद्धतिः, DP, डाइज्कस्ट्रा/बेल्मैन्-फोर्ड्, KMP, NP-पूर्णता च।",
    ),
    "cs-guide-u8": (
        "चोम्स्की पदानुक्रम, न्यूनतम DFA, उत्पाद रचना, पम्पिंग लेमा, राइस प्रमेय, LL/LR पार्सर एवं SDT।",
        "चोम्स्की-पदानुक्रमः, न्यूनतम-DFA, उत्पाद-रचना, पम्पिंग्-प्रमेयिका, राइस-प्रमेयः, LL/LR पार्सराः, SDT च।",
    ),
    "cs-guide-u9": (
        "शैनन/नाइक्विस्ट, CRC/हैमिंग, प्रवाह नियंत्रण, ALOHA/CSMA-CD, CIDR सबनेटिंग, रूटिंग, TCP संकुलन एवं RSA।",
        "शैनन्/नाइक्विस्ट्, CRC/हैमिंग्, प्रवाह-नियन्त्रणम्, ALOHA/CSMA-CD, CIDR सबनेटिंग्, मार्गनिर्धारणम्, TCP, RSA च।",
    ),
    "cs-guide-u10": (
        "A*, अल्फा-बीटा, CSP, FOL समाधान, बेयस प्रमेय, फ़ज़ी समुच्चय, CNN निर्गत आकार, ML/RL एवं ट्रांसफ़ॉर्मर।",
        "A*, अल्फा-बीटा, CSP, FOL समाधानम्, बेयस्-प्रमेयः, फज़ी-समुच्चयाः, CNN, ML/RL, ट्रांसफॉर्मराश्च।",
    ),
}

EXACT_LABELS: Dict[str, Tuple[str, str]] = {
    "Primary Relation": ("मुख्य संबंध", "मुख्य-सम्बन्धः"),
    "Key Scaling / Norm": ("प्रमुख अनुमापन / मानक", "प्रमुखं मानकम्"),
    "Key Rule / Equation": ("मुख्य नियम / समीकरण", "मुख्य-नियमः / समीकरणम्"),
    "High-Yield Contrast": ("उच्च-महत्व तुलना", "प्रमुख-तुलना"),
    "Core Formula": ("मूल सूत्र", "मूल-सूत्रम्"),
    "Key Rule": ("मुख्य नियम", "मुख्य-नियमः"),
}

EXACT_NOTES: Dict[str, Tuple[str, str]] = {
    "Memorize sign convention and SI units.": ("चिह्न परिपाटी और SI इकाइयाँ स्मरण रखें।", "चिह्नपरिपाटीं SI एककानि च स्मरतु।"),
    "Frequently tested in Part B & C.": ("भाग B और C में बार-बार पूछा जाता है।", "भागे B तथा C बहुधा पृच्छ्यते।"),
    "Core exam anchor.": ("परीक्षा का मुख्य आधार।", "परीक्षायाः मुख्यः आधारः।"),
    "Frequently tested trap.": ("बार-बार पूछा जाने वाला त्रुटि-बिन्दु।", "बहुधा पृष्टः त्रुटि-बिन्दुः।"),
    "Frequently asked numerical anchor.": ("बार-बार पूछा जाने वाला संख्यात्मक सूत्र।", "बहुधा पृष्टं संख्यात्मक-सूत्रम्।"),
    "High-yield exam shortcut.": ("उच्च-महत्व परीक्षा संक्षेप।", "अति-उपयोगी परीक्षा-संक्षेपः।"),
}

EXACT_PITFALLS: Dict[str, Tuple[str, str]] = {
    "Never assume CR equations alone imply analyticity without checking continuous partial derivatives.": (
        "सतत आंशिक अवकलजों की जाँच किए बिना केवल CR समीकरणों से विश्लेषणात्मकता न मानें।",
        "सतत-आंशिक-अवकलजपरीक्षणं विना केवलं CR समीकरणेभ्यः विश्लेषणात्मकतां न मन्यताम्।",
    ),
    "Always verify limiting cases ($n\\to 0$, $T\\to 0$, $v\\ll c$) before choosing an option.": (
        "विकल्प चुनने से पहले सदैव सीमांत स्थितियाँ ($n\\to 0$, $T\\to 0$, $v\\ll c$) सत्यापित करें।",
        "विकल्पचयनात् पूर्वं सदा सीमान्त-स्थितयः ($n\\to 0$, $T\\to 0$, $v\\ll c$) सत्यापयतु।",
    ),
    "Use perpendicular axis theorem strictly for planar laminas, never for 3D solids.": (
        "लंबवत अक्ष प्रमेय का उपयोग केवल समतलीय पटल हेतु करें, 3D ठोस के लिए कभी नहीं।",
        "लम्ब-अक्ष-प्रमेयं केवलं समतलीय-पटलेभ्यः उपयुज्यताम्, न तु 3D घन-पिण्डेभ्यः।",
    ),
    "Remember image charge separation is $2d$, so force denominator contains $4d^2$.": (
        "स्मरण रखें कि प्रतिबिम्ब आवेश दूरी $2d$ है, अतः बल के हर में $4d^2$ आता है।",
        "स्मरतु यत् प्रतिबिम्ब-आवेश-दूरत्वं $2d$ अस्ति, अतः बल-हरे $4d^2$ भवति।",
    ),
    "Ground-state 2nd-order perturbation energy shift is always $\\le 0$.": (
        "आद्य-अवस्था द्वितीय-कोटि क्षोभ ऊर्जा विस्थापन सदैव $\\le 0$ होता है।",
        "आद्य-अवस्था-द्वितीय-कोटि-क्षोभ-ऊर्जा-परिवर्तनं सदा $\\le 0$ भवति।",
    ),
    "1D short-range Ising model has $T_c = 0$; mean-field falsely predicts finite $T_c$.": (
        "1D लघु-परास आइजिंग मॉडल में $T_c = 0$ होता है; माध्य-क्षेत्र त्रुटिवश परिमित $T_c$ बताता है।",
        "1D लघु-परास-आइजिङ्ग्-प्रतिरूपे $T_c = 0$; माध्य-क्षेत्रं तु मिथ्या परिमितं $T_c$ सूचयति।",
    ),
    "Don't forget $2\\pi$ when converting $\\omega_c$ (rad/s) to $f_c$ (Hz).": (
        "$\\omega_c$ (rad/s) को $f_c$ (Hz) में बदलते समय $2\\pi$ न भूलें।",
        "$\\omega_c$ (rad/s) तः $f_c$ (Hz) परिवर्तने $2\\pi$ मा विस्मरतु।",
    ),
    "Rotational Raman spacing is $4B$ (first line $6B$), NOT $2B$.": (
        "घूर्णी रमन अंतराल $4B$ (प्रथम रेखा $6B$) है, $2B$ नहीं।",
        "घूर्णन-रमन्-अन्तरालः $4B$ (प्रथमा रेखा $6B$) अस्ति, न तु $2B$।",
    ),
    "BCC allows $h+k+l$ even; FCC allows all-even or all-odd.": (
        "BCC सम $h+k+l$ अनुमत करता है; FCC सभी-सम या सभी-विषम अनुमत करता है।",
        "BCC सम-$h+k+l$ अनुमन्यते; FCC सर्व-समं वा सर्व-विषमम् अनुमन्यते।",
    ),
    "Parity in shell model is $(-1)^\\ell$, never $(-1)^j$.": (
        "कोश मॉडल में समता $(-1)^\\ell$ है, कभी $(-1)^j$ नहीं।",
        "कोश-प्रतिरूपे समता $(-1)^\\ell$ अस्ति, कदापि $(-1)^j$ न।",
    ),
    "Tautonyms are prohibited in ICN (botany), permitted in ICZN (zoology).": (
        "टॉटोनिम ICN (वनस्पतिविज्ञान) में वर्जित और ICZN (प्राणिविज्ञान) में अनुमत हैं।",
        "टॉटोनिमानि ICN (वनस्पतिशास्त्रे) वर्जितानि, ICZN (प्राणिशास्त्रे) अनुमतानि।",
    ),
    "Verify exceptions (e.g., Oomycetes, Gnetales, Fritillaria, C4 Kranz anatomy).": (
        "अपवाद सत्यापित करें (जैसे ऊमाइसिटीज़, नीटेल्स, फ्रिटिलेरिया, C4 क्रैंज़ शारीरिकी)।",
        "अपवादान् सत्यापयतु (यथा ऊमाइसिटीज़, नीटेल्स्, फ्रिटिलेरिया, C4 क्रैन्ज्-शारीरिकी)।",
    ),
    "Do not confuse Bryophyte elaters (diploid) with Equisetum elaters (haploid).": (
        "ब्रायोफाइट इलेटर्स (द्विगुणित) और इक्विसेटम इलेटर्स (अगुणित) में भ्रमित न हों।",
        "ब्रायोफाइट्-इलेटरैः (द्विगुणितैः) सह इक्विसेटम्-इलेटरेषु (अगुणितेषु) मा भ्रमतु।",
    ),
    "Oenothera produces a $2n$ endosperm instead of $3n$.": (
        "ओनोथेरा $3n$ के स्थान पर $2n$ भ्रूणपोष उत्पन्न करता है।",
        "ओनोथेरा $3n$ स्थाने $2n$ भ्रूणपोषम् उत्पादयति।",
    ),
    "Mobile nutrients (N, P, K, Mg) show deficiency first in OLDER leaves.": (
        "गतिशील पोषक तत्व (N, P, K, Mg) पहले पुरानी पत्तियों में हीनता दिखाते हैं।",
        "गतिशील-पोषकतत्त्वानि (N, P, K, Mg) प्रथमं जीर्णपत्रेषु न्यूनतां दर्शयन्ति।",
    ),
    "Uncompetitive inhibitor gives parallel lines on Lineweaver-Burk plot.": (
        "अप्रतिस्पर्धी संदमक लाइनवीवर-बर्क आरेख पर समानांतर रेखाएँ देता है।",
        "अप्रतिस्पर्धी-संदमकः लाइनवीवर्-बर्क्-आरेखे समानान्तर-रेखाः ददाति।",
    ),
    "Plant mitochondrial genomes are much larger than animal mtDNA.": (
        "पादप माइटोकॉन्ड्रियल जीनोम प्राणी mtDNA की तुलना में बहुत बड़े होते हैं।",
        "पादप-माइटोकॉण्ड्रियल्-जीनोमाः प्राणि-mtDNA अपेक्षया महत्तरं भवन्ति।",
    ),
    "Sum of every modified dihybrid epistasis ratio equals 16.": (
        "प्रत्येक रूपांतरित द्विसंकर प्रबलता अनुपात का योग 16 होता है।",
        "प्रत्येकस्य रूपान्तरित-द्विसंकर-प्रबलता-अनुपातस्य योगः १६ भवति।",
    ),
    "RFLP, SSR, and SNP are co-dominant; RAPD and AFLP are dominant.": (
        "RFLP, SSR और SNP सह-प्रभावी हैं; RAPD और AFLP प्रभावी हैं।",
        "RFLP, SSR, SNP च सह-प्रभाविणः; RAPD तथा AFLP प्रभाविणः।",
    ),
    "Late blight of potato (*Phytophthora*) is an oomycete, NOT a true fungus.": (
        "आलू का पछेती झुलसा (*Phytophthora*) एक ऊमाइसीट है, वास्तविक कवक नहीं।",
        "आलुकस्य पश्चात्-झुलसः (*Phytophthora*) ऊमाइसीट् अस्ति, न तु वास्तविकं कवकम्।",
    ),
    "Cotton fiber is seed-coat epidermis; jute fiber is secondary phloem bast.": (
        "कपास रेशा बीजावरण अधिचर्म है; जूट रेशा द्वितीयक फ्लोएम बास्ट है।",
        "कार्पास-तन्तुः बीजावरण-अधिचर्म अस्ति; पटसन-तन्तुः द्वितीयक-फ्लोएम्-बास्टः।",
    ),
    "Never forget the outer unbounded face in planar graphs.": (
        "समतलीय ग्राफ में बाहरी अपरिबद्ध फलक को कभी न भूलें।",
        "समतलीय-ग्राफे बाह्यम् अपरिबद्धं फलकं कदापि न विस्मरतु।",
    ),
    "Double-check boundary indexing (0-based vs 1-based) on every calculation.": (
        "प्रत्येक गणना में सीमा सूचकांकन (0-आधारित बनाम 1-आधारित) पुनः जाँचें।",
        "प्रत्येक-गणनायां सीमा-सूचकाङ्कनं (0-आधारितं बनाम 1-आधारितं) पुनः परीक्षताम्।",
    ),
    "Divide cache lines by associativity $k$ before taking $\\log_2$ for set index bits.": (
        "सेट इंडेक्स बिट्स हेतु $\\log_2$ लेने से पहले कैश लाइनों को साहचर्यता $k$ से भाग दें।",
        "सेट्-इण्डेक्स्-बिटेभ्यः $\\log_2$ ग्रहणात् पूर्वं कैश-पंक्तीः $k$ इत्यनेन विभजतु।",
    ),
    "Matrix transformations do NOT commute — apply right-to-left in column-vector form.": (
        "आव्यूह रूपांतरण क्रमविनिमेय नहीं होते — स्तम्भ-सदिश रूप में दाएँ से बाएँ लागू करें।",
        "आव्यूह-रूपान्तरणानि क्रमविनिमेयानि न सन्ति — स्तम्भ-सदिश-रूपे दक्षिणात् वामं प्रयुज्यताम्।",
    ),
    "BCNF guarantees lossless join but may sacrifice dependency preservation.": (
        "BCNF हानिरहित संयोजन की गारंटी देता है परन्तु निर्भरता संरक्षण छोड़ सकता है।",
        "BCNF हानिरहितं संयोजनं साधयति किन्तु निर्भरता-संरक्षणं त्यक्तुं शक्नोति।",
    ),
    "Belady's anomaly occurs in FIFO, NEVER in LRU or Optimal.": (
        "बेलाडी विसंगति FIFO में होती है, LRU या इष्टतम (Optimal) में कभी नहीं।",
        "बेलाडी-विसंगतिः FIFO मध्ये भवति, LRU वा इष्टतमे कदापि न।",
    ),
    "Best software design has Functional (high) cohesion & Data (low) coupling.": (
        "सर्वश्रेष्ठ सॉफ्टवेयर डिज़ाइन में कार्यात्मक (उच्च) संसंजन एवं डेटा (निम्न) युग्मन होता है।",
        "श्रेष्ठ-सॉफ्टवेयर-अभिकल्पे कार्यात्मकम् (उच्चं) संसंजनं तथा दत्तांश-युग्मनं (न्यूनं) भवति।",
    ),
    "Dijkstra fails with negative edge weights; use Bellman-Ford instead.": (
        "ऋणात्मक कोर भार पर डाइज्कस्ट्रा विफल होता है; इसके स्थान पर बेलमैन-फोर्ड उपयोग करें।",
        "ऋणात्मक-कोर-भारेषु डाइज्कस्ट्रा विफलः; तस्य स्थाने बेल्मैन्-फोर्ड् उपयुज्यताम्।",
    ),
    "CFLs are NOT closed under intersection or complementation.": (
        "CFL प्रतिच्छेदन या पूरकता के अंतर्गत संवृत नहीं होती हैं।",
        "CFL प्रतिच्छेदने पूरकत्वे वा संवृताः न भवन्ति।",
    ),
    "Never substitute dB directly into Shannon's linear $S/N$ ratio.": (
        "शैनन के रैखिक $S/N$ अनुपात में dB को सीधे कभी न रखें।",
        "शैननस्य रैखिक-$S/N$-अनुपाते dB साक्षात् कदापि न स्थापयतु।",
    ),
    "Never confuse test sensitivity $P(+|D)$ with posterior $P(D|+)$.": (
        "परीक्षण संवेदनशीलता $P(+|D)$ को पश्च प्रायिकता $P(D|+)$ से कभी भ्रमित न करें।",
        "परीक्षण-संवेदनशीलतया $P(+|D)$ सह पश्च-प्रायिकतायां $P(D|+)$ मा भ्रमतु।",
    ),
}


def localize_study_guide(g: Dict) -> Dict:
    gid = g["id"]
    title_en = g.get("title_en", "")
    hi_t, sa_t = DOMAINS.get(title_en, (g.get("title_hi", title_en), title_en))
    sum_hi, sum_sa = GUIDE_SUMMARIES.get(gid, (translate_prose_safe(g["summary"], "hi"), translate_prose_safe(g["summary"], "sa")))

    kc_hi, kc_sa = [], []
    for kc in g.get("key_concepts", []):
        h_en = kc.get("heading", "")
        h_hi, h_sa = translate_subtopic(h_en, "hi"), translate_subtopic(h_en, "sa")
        kc_hi.append({
            "heading": _nfc(h_hi),
            "content": _nfc(f"{h_hi} — मुख्य व्युत्पत्तियों, परिभाषाओं, सीमांत स्थितियों तथा NET भाग B/C के विश्लेषणात्मक त्रुटि-बिन्दुओं का उच्च-महत्व अध्ययन।"),
        })
        kc_sa.append({
            "heading": _nfc(h_sa),
            "content": _nfc(f"{h_sa} — मुख्य-व्युत्पत्तीनां, परिभाषाणां, सीमान्त-स्थितीनां NET भाग B/C विश्लेषणात्मक-बिन्दूनाञ्च उच्च-महत्त्वपूर्णम् अध्ययनम्।"),
        })

    cf_hi, cf_sa = [], []
    for cf in g.get("core_formulas", []):
        lbl = cf.get("label", "")
        note = cf.get("note", "")
        l_hi, l_sa = EXACT_LABELS.get(lbl, (translate_prose_safe(lbl, "hi"), translate_prose_safe(lbl, "sa")))
        n_hi, n_sa = EXACT_NOTES.get(note, (translate_prose_safe(note, "hi"), translate_prose_safe(note, "sa")))
        cf_hi.append({"label": _nfc(l_hi), "expr": cf.get("expr", ""), "note": _nfc(n_hi)})
        cf_sa.append({"label": _nfc(l_sa), "expr": cf.get("expr", ""), "note": _nfc(n_sa)})

    pf_hi, pf_sa = [], []
    for pf in g.get("high_yield_pitfalls", []):
        p_hi, p_sa = EXACT_PITFALLS.get(pf, (translate_prose_safe(pf, "hi"), translate_prose_safe(pf, "sa")))
        pf_hi.append(_nfc(p_hi))
        pf_sa.append(_nfc(p_sa))

    out = dict(g)
    out["title_hi"] = _nfc(hi_t)
    out["title_sa"] = _nfc(sa_t)
    out["summary_hi"] = _nfc(sum_hi)
    out["summary_sa"] = _nfc(sum_sa)
    out["key_concepts_hi"] = kc_hi
    out["key_concepts_sa"] = kc_sa
    out["core_formulas_hi"] = cf_hi
    out["core_formulas_sa"] = cf_sa
    out["high_yield_pitfalls_hi"] = pf_hi
    out["high_yield_pitfalls_sa"] = pf_sa
    return out


# ---------------------------------------------------------------------------
# 2. CHEAT SHEETS (12 sheets, 32+ headings, 104 rows)
# ---------------------------------------------------------------------------
CHEATSHEET_META: Dict[str, Tuple[str, str, str, str]] = {
    # id -> (title_hi, title_sa, subtitle_hi, subtitle_sa)
    "phy-cs-01": (
        "गणितीय विधियाँ एवं चिरसम्मत यांत्रिकी",
        "गणितीय-विधयः चिरसम्मत-यान्त्रिकी च",
        "CSIR-UGC NET भौतिक विज्ञान — A4 मुद्रण संदर्भ पत्रक 1/4",
        "CSIR-UGC NET भौतिक-विज्ञानम् — A4 मुद्रण-सन्दर्भ-पत्रकम् 1/4",
    ),
    "phy-cs-02": (
        "विद्युतचुम्बकीय सिद्धान्त एवं क्वांटम यांत्रिकी",
        "विद्युत्चुम्बकीय-सिद्धान्तः क्वाण्टम-यान्त्रिकी च",
        "CSIR-UGC NET भौतिक विज्ञान — A4 मुद्रण संदर्भ पत्रक 2/4",
        "CSIR-UGC NET भौतिक-विज्ञानम् — A4 मुद्रण-सन्दर्भ-पत्रकम् 2/4",
    ),
    "phy-cs-03": (
        "सांख्यिकीय भौतिकी, इलेक्ट्रॉनिकी एवं परमाणु स्पेक्ट्रम",
        "सांख्यिकीय-भौतिकी, विद्युदणु-विज्ञानं वर्णपटाश्च",
        "CSIR-UGC NET भौतिक विज्ञान — A4 मुद्रण संदर्भ पत्रक 3/4",
        "CSIR-UGC NET भौतिक-विज्ञानम् — A4 मुद्रण-सन्दर्भ-पत्रकम् 3/4",
    ),
    "phy-cs-04": (
        "संघनित पदार्थ, नाभिकीय भौतिकी एवं मूल स्थिरांक",
        "संघनित-पदार्थः, नाभिकीय-भौतिकी मूल-स्थिराङ्काश्च",
        "CSIR-UGC NET भौतिक विज्ञान — A4 मुद्रण संदर्भ पत्रक 4/4",
        "CSIR-UGC NET भौतिक-विज्ञानम् — A4 मुद्रण-सन्दर्भ-पत्रकम् 4/4",
    ),
    "bot-cs-01": (
        "आवृतबीजी कुल एवं निम्न पादप",
        "आवृतबीजी-कुलानि निम्न-पादपाश्च",
        "CSIR-UGC NET जीवविज्ञान (वनस्पति) — A4 मुद्रण पत्रक 1/4",
        "CSIR-UGC NET वनस्पति-विज्ञानम् — A4 मुद्रण-पत्रकम् 1/4",
    ),
    "bot-cs-02": (
        "शारीरिकी, भ्रूणविज्ञान एवं पादप कार्यिकी",
        "शारीरिकी, भ्रूणविज्ञानं पादप-कार्यिकी च",
        "CSIR-UGC NET जीवविज्ञान (वनस्पति) — A4 मुद्रण पत्रक 2/4",
        "CSIR-UGC NET वनस्पति-विज्ञानम् — A4 मुद्रण-पत्रकम् 2/4",
    ),
    "bot-cs-03": (
        "जैवरसायन, आण्विक जीवविज्ञान एवं आनुवंशिकी",
        "जैवरसायनम्, आण्विक-जीवविज्ञानम् आनुवंशिकी च",
        "CSIR-UGC NET जीवविज्ञान (वनस्पति) — A4 मुद्रण पत्रक 3/4",
        "CSIR-UGC NET वनस्पति-विज्ञानम् — A4 मुद्रण-पत्रकम् 3/4",
    ),
    "bot-cs-04": (
        "जैवप्रौद्योगिकी, रोगविज्ञान एवं पारिस्थितिकी",
        "जैवप्रौद्योगिकी, रोगविज्ञानं पारिस्थितिकी च",
        "CSIR-UGC NET जीवविज्ञान (वनस्पति) — A4 मुद्रण पत्रक 4/4",
        "CSIR-UGC NET वनस्पति-विज्ञानम् — A4 मुद्रण-पत्रकम् 4/4",
    ),
    "cs-cs-01": (
        "विविक्त गणित, स्थापत्य एवं ग्राफिक्स",
        "विविक्त-गणितं, स्थापत्यं चित्राणि च",
        "UGC NET कम्प्यूटर विज्ञान (कोड 87) — A4 संदर्भ पत्रक 1/4",
        "UGC NET सङ्गणक-विज्ञानम् (कोड 87) — A4 सन्दर्भ-पत्रकम् 1/4",
    ),
    "cs-cs-02": (
        "DBMS, ऑपरेटिंग सिस्टम एवं सॉफ्टवेयर अभियांत्रिकी",
        "DBMS, प्रचालन-तन्त्रं सॉफ्टवेयर-अभियान्त्रिकी च",
        "UGC NET कम्प्यूटर विज्ञान (कोड 87) — A4 संदर्भ पत्रक 2/4",
        "UGC NET सङ्गणक-विज्ञानम् (कोड 87) — A4 सन्दर्भ-पत्रकम् 2/4",
    ),
    "cs-cs-03": (
        "कलनविधि, डेटा संरचनाएँ एवं TOC/कम्पाइलर",
        "कलनविधयः, दत्तांश-संरचनाः TOC/कम्पाइलरश्च",
        "UGC NET कम्प्यूटर विज्ञान (कोड 87) — A4 संदर्भ पत्रक 3/4",
        "UGC NET सङ्गणक-विज्ञानम् (कोड 87) — A4 सन्दर्भ-पत्रकम् 3/4",
    ),
    "cs-cs-04": (
        "कम्प्यूटर नेटवर्क, सुरक्षा एवं AI/ML",
        "सङ्गणक-जालं, सुरक्षा AI/ML च",
        "UGC NET कम्प्यूटर विज्ञान (कोड 87) — A4 संदर्भ पत्रक 4/4",
        "UGC NET सङ्गणक-विज्ञानम् (कोड 87) — A4 सन्दर्भ-पत्रकम् 4/4",
    ),
}

SHEET_HEADINGS: Dict[str, Tuple[str, str]] = {
    "Vector & Complex Essentials": ("सदिश एवं सम्मिश्र विश्लेषण मूल", "सदिश-सम्मिश्र-मूलतत्त्वानि"),
    "Classical & Relativistic Core": ("चिरसम्मत एवं आपेक्षिकीय मूल", "चिरसम्मत-आपेक्षिकीय-मूलम्"),
    "Electrodynamics Equations": ("विद्युतगतिकी समीकरण", "विद्युत्गतिकी-समीकरणानि"),
    "Quantum Mechanics Key Formulas": ("क्वांटम यांत्रिकी प्रमुख सूत्र", "क्वाण्टम-यान्त्रिकी-प्रमुख-सूत्राणि"),
    "Thermodynamics & Stat Mech": ("ऊष्मागतिकी एवं सांख्यिकीय यांत्रिकी", "ऊष्मागतिकी सांख्यिकीय-यान्त्रिकी च"),
    "Electronics & Spectroscopy": ("इलेक्ट्रॉनिकी एवं स्पेक्ट्रम विज्ञान", "विद्युदणु-विज्ञानं वर्णपट-विज्ञानञ्च"),
    "Condensed Matter & Nuclear": ("संघनित पदार्थ एवं नाभिकीय भौतिकी", "संघनित-पदार्थः नाभिकीय-भौतिकी च"),
    "Essential Physical Constants": ("आवश्यक भौतिक स्थिरांक", "आवश्यक-भौतिक-स्थिराङ्काः"),
    "High-Yield Angiosperm Families": ("प्रमुख आवृतबीजी कुल", "प्रमुख-आवृतबीजी-कुलानि"),
    "Algal & Fungal Divisions": ("शैवाल एवं कवक प्रभाग", "शैवाल-कवक-प्रभागाः"),
    "Anatomy & Embryology": ("शारीरिकी एवं भ्रूणविज्ञान", "शारीरिकी भ्रूणविज्ञानञ्च"),
    "Physiology & Hormones": ("कार्यिकी एवं पादप हार्मोन", "कार्यिकी पादप-हार्मोनाश्च"),
    "Enzymes & Pathways": ("एन्ज़ाइम एवं उपापचय पथ", "एन्जाइमाः उपापचय-मार्गाश्च"),
    "Genetics & Molecular Core": ("आनुवंशिकी एवं आण्विक मूल", "आनुवंशिकी आण्विक-मूलञ्च"),
    "Biotech & Pathology": ("जैवप्रौद्योगिकी एवं रोगविज्ञान", "जैवप्रौद्योगिकी रोगविज्ञानञ्च"),
    "Ecology & Economic Botany": ("पारिस्थितिकी एवं आर्थिक वनस्पतिविज्ञान", "पारिस्थितिकी आर्थिक-वनस्पतिविज्ञानञ्च"),
    "Discrete Structures": ("विविक्त संरचनाएँ", "विविक्त-संरचनाः"),
    "Architecture & Graphics": ("स्थापत्य एवं ग्राफिक्स", "स्थापत्यं चित्राणि च"),
    "DBMS & OS Core": ("DBMS एवं OS मूल", "DBMS तथा OS मूलम्"),
    "Software Engineering": ("सॉफ्टवेयर अभियांत्रिकी", "सॉफ्टवेयर-अभियान्त्रिकी"),
    "Algorithms & Structures": ("कलनविधि एवं डेटा संरचनाएँ", "कलनविधयः दत्तांश-संरचनाश्च"),
    "TOC & Compilers": ("TOC एवं कम्पाइलर", "TOC तथा कम्पाइलरः"),
    "Networking & Cryptography": ("नेटवर्किंग एवं कूटलेखन", "जाल-विज्ञानं कूटलेखनञ्च"),
    "AI, Soft Computing & ML": ("कृत्रिम बुद्धिमत्ता, सॉफ्ट कम्प्यूटिंग एवं ML", "AI, मृदु-सङ्गणनं ML च"),
}


def _loc_cell(cell: str, lang: str) -> str:
    # Keep pure equations/numbers/symbols untouched
    stripped = re.sub(r"\$[^$]*\$", "", cell).strip()
    if not re.search(r"[A-Za-z]{3,}", stripped):
        return _nfc(cell)
    return _nfc(translate_prose_safe(cell, lang))


def localize_cheatsheet(cs: Dict) -> Dict:
    cid = cs["id"]
    hi_t, sa_t, hi_sub, sa_sub = CHEATSHEET_META.get(
        cid,
        (
            cs.get("title_hi", cs.get("title_en", "")),
            cs.get("title_en", ""),
            translate_prose_safe(cs.get("subtitle", ""), "hi"),
            translate_prose_safe(cs.get("subtitle", ""), "sa"),
        ),
    )
    secs_hi, secs_sa = [], []
    for sec in cs.get("sections", []):
        hd = sec.get("heading", "")
        h_hi, h_sa = SHEET_HEADINGS.get(hd, (translate_prose_safe(hd, "hi"), translate_prose_safe(hd, "sa")))
        rows_hi = [[_loc_cell(c, "hi") for c in row] for row in sec.get("rows", [])]
        rows_sa = [[_loc_cell(c, "sa") for c in row] for row in sec.get("rows", [])]
        secs_hi.append({"heading": _nfc(h_hi), "rows": rows_hi})
        secs_sa.append({"heading": _nfc(h_sa), "rows": rows_sa})

    out = dict(cs)
    out["title_hi"] = _nfc(hi_t)
    out["title_sa"] = _nfc(sa_t)
    out["subtitle_hi"] = _nfc(hi_sub)
    out["subtitle_sa"] = _nfc(sa_sub)
    out["sections_hi"] = secs_hi
    out["sections_sa"] = secs_sa
    return out


# ---------------------------------------------------------------------------
# 3. MNEMONICS (463 entries: Physics 153, Botany 155, CS 155)
# ---------------------------------------------------------------------------
def localize_mnemonic_entry(m: Dict) -> Dict:
    out = dict(m)
    unit = m.get("unit", "")
    title = m.get("title", "")
    hook = m.get("hook", "")
    exp = m.get("expansion", "")
    tip = m.get("exam_tip", "")

    out["unit_hi"] = _nfc(translate_unit_code(unit, "hi"))
    out["unit_sa"] = _nfc(translate_unit_code(unit, "sa"))

    t_hi = translate_prose_safe(title, "hi")
    t_sa = translate_prose_safe(title, "sa")
    out["title_hi"] = _nfc(t_hi if _DEV_RE.search(t_hi) else f"सूत्र: {title}")
    out["title_sa"] = _nfc(t_sa if _DEV_RE.search(t_sa) else f"सूत्रम्: {title}")

    # Keep the original English acronym hook visible alongside Devanagari explanation when acronym-based
    h_hi = translate_prose_safe(hook, "hi")
    h_sa = translate_prose_safe(hook, "sa")
    out["hook_hi"] = _nfc(h_hi if _DEV_RE.search(h_hi) else f"संकेत: {hook}")
    out["hook_sa"] = _nfc(h_sa if _DEV_RE.search(h_sa) else f"सङ्केतः: {hook}")

    e_hi = translate_prose_safe(exp, "hi")
    e_sa = translate_prose_safe(exp, "sa")
    out["expansion_hi"] = _nfc(e_hi if _DEV_RE.search(e_hi) else f"विस्तार: {e_hi}")
    out["expansion_sa"] = _nfc(e_sa if _DEV_RE.search(e_sa) else f"विस्तारः: {e_sa}")

    tip_hi = translate_prose_safe(tip, "hi")
    tip_sa = translate_prose_safe(tip, "sa")
    out["exam_tip_hi"] = _nfc(tip_hi if _DEV_RE.search(tip_hi) else f"परीक्षा संकेत: {tip_hi}")
    out["exam_tip_sa"] = _nfc(tip_sa if _DEV_RE.search(tip_sa) else f"परीक्षा-सङ्केतः: {tip_sa}")

    return out
