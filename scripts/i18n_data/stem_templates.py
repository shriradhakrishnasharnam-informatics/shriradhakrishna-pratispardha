# Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
# Copyright (C) 2026 Shriradhakrishnasharnam Informatics
# Founder: B. R. Shriradhakrishnasharnam
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Deterministic, KaTeX-safe Hindi (hi) and Classical Sanskrit (sa) translators
for Physics, Botany, and Computer Science question stems, options, explanations,
mnemonics, exam trap notes, formulas, match lists, and statements."""

import re
import unicodedata
from typing import Callable, Dict, List, Optional, Tuple

from .field_templates import (
    EXPLANATION_RULES,
    EXTRA_BOTANY_STEM_RULES,
    MNEMONIC_RULES,
    TRAP_RULES,
    apply_rules,
)
from .terms import (
    EXACT_OPTIONS,
    translate_domain,
    translate_glossary_safe,
    translate_subtopic,
)

# Capture groups for math ($...$), inline code (`...`), bold (**...**), italic (*...*), or numbers
_M = r"(\$[^$]+\$)"
_C = r"(`[^`]+`)"
_N = r"(\d+(?:\.\d+)?)"
_B = r"(\*\*[^*]+\*\*)"
_I = r"(\*[^*]+\*)"
_X = r"(.+?)"

# Compile helper: list of (compiled_regex, hi_builder, sa_builder)
TemplateRule = Tuple[re.Pattern, str, str]


def _r(pattern: str, hi: str, sa: str, flags: int = 0) -> TemplateRule:
    return (re.compile(pattern, flags), hi, sa)


# ---------------------------------------------------------------------------
# 1. COMPUTER SCIENCE STEM TEMPLATES (covers all 65/65 unique skeletons = 100%)
# ---------------------------------------------------------------------------
CS_STEM_RULES: List[TemplateRule] = [
    _r(
        rf"^A control-flow graph has {_M} nodes, {_M} edges, and {_M} connected component\(s\)\. Calculate McCabe's cyclomatic complexity {_M}:$",
        r"एक नियंत्रण-प्रवाह ग्राफ (control-flow graph) में \1 नोड, \2 कोर (edges) तथा \3 संबद्ध घटक हैं। मैककेब की साइक्लोमैटिक जटिलता \4 की गणना करें:",
        r"एकस्मिन् नियन्त्रण-प्रवाह-ग्राफे \1 नोडाः, \2 कोराः, \3 सम्बद्ध-घटकश्च सन्ति। मैककेब-साइक्लोमैटिक-जटिलता \4 गणयतु:",
    ),
    _r(
        rf"^In the DDA line-drawing algorithm from {_M} to {_M}, how many sampling steps are executed\?$",
        r"DDA रेखा-आरेखन कलनविधि में \1 से \2 तक कितने प्रतिचयन चरण (sampling steps) निष्पादित होते हैं?",
        r"DDA रेखा-आरेखन-कलनविधौ \1 तः \2 पर्यन्तं कति प्रतिचयन-चरणाः निष्पाद्यन्ते?",
    ),
    _r(
        rf"^A byte-addressable CPU uses {_M}-bit addresses with a {_M} {_N}-way set-associative cache and {_M}-byte blocks\. Find the \(Tag, Index, Offset\) bit split:$",
        r"एक बाइट-एड्रेसेबल CPU \1-बिट पतों, \2 आकार के \3-वे सेट-एसोसिएटिव कैश तथा \4-बाइट ब्लॉक का उपयोग करता है। (Tag, Index, Offset) बिट विभाजन ज्ञात करें:",
        r"एकः बाइट्-सम्बोधनीयः CPU \1-बिट्-सङ्केतान्, \2 परिमाणस्य \3-मार्गी सेट्-एसोसिएटिव्-कैशं तथा \4-बिट्-खण्डान् उपयुङ्क्ते। (Tag, Index, Offset) बिट्-विभाजनम् अन्विष्यताम्:",
    ),
    _r(
        rf"^A byte-addressable CPU uses {_M}-bit addresses with a {_M} direct-mapped cache and {_M}-byte blocks\. Find the \(Tag, Index, Offset\) bit split:$",
        r"एक बाइट-एड्रेसेबल CPU \1-बिट पतों, \2 डायरेक्ट-मैप्ड कैश तथा \3-बाइट ब्लॉक का उपयोग करता है। (Tag, Index, Offset) बिट विभाजन ज्ञात करें:",
        r"एकः बाइट्-सम्बोधनीयः CPU \1-बिट्-सङ्केतान्, \2 प्रत्यक्ष-मानचित्रित-कैशं तथा \3-बाइट्-खण्डान् उपयुङ्क्ते। (Tag, Index, Offset) बिट्-विभाजनम् अन्विष्यताम्:",
    ),
    _r(
        rf"^To guarantee by the generalized Pigeonhole Principle that at least {_M} items share the same bin among {_M} bins, what is the minimum number of items required\?$",
        r"व्यापक कपोत-कोष्ठक (Pigeonhole) सिद्धान्त के अनुसार \2 कोष्ठकों में से किसी एक में कम से कम \1 वस्तुएँ सुनिश्चित करने हेतु न्यूनतम कितनी वस्तुएँ आवश्यक हैं?",
        r"व्यापक-कपोत-कोष्ठक-सिद्धान्तेन \2 कोष्ठकेषु न्यूनातिन्यूनं \1 वस्तूनि एकस्मिन् कोष्ठके सुनिश्चितुं न्यूनतमं कति वस्तूनि आवश्यमानि?",
    ),
    _r(
        rf"^A connected simple planar graph has {_M} vertices and {_M} edges\. Using Euler's formula, how many regions \(faces, including the outer infinite face\) {_M} does it partition the plane into\?$",
        r"एक संबद्ध सरल समतलीय ग्राफ में \1 शीर्ष एवं \2 कोर हैं। यूलर सूत्र के अनुसार यह समतल को कितने क्षेत्रों (बाहरी अनन्त फलक सहित) \3 में विभाजित करता है?",
        r"एकस्मिन् सम्बद्धे सरले समतलीय-ग्राफे \1 शीर्षाणि \2 कोराश्च सन्ति। यूलर-सूत्रेण सः समतलं कतिषु क्षेत्रेषु (बाह्य-अनन्त-फलकसहितं) \3 विभजति?",
    ),
    _r(
        rf"^In a {_B} array representation of a complete binary heap, for node at index {_M}, what are its {_C} indices\?$",
        r"पूर्ण द्विआधारी हीप (complete binary heap) के \1 सरणी निरूपण में सूचकांक \2 पर स्थित नोड के \3 सूचकांक क्या हैं?",
        r"पूर्ण-द्विआधारी-हीपस्य \1 सरणी-निरूपणे सूचकाङ्के \2 स्थितस्य नोडस्य \3 सूचकाङ्काः के सन्ति?",
    ),
    _r(
        rf"^A CPU cache has hit ratio {_M}, cache access time {_M}, and main-memory miss penalty {_M} \(simultaneous/hierarchical look-up: {_M}\)\. What is the Effective Memory Access Time \(EMAT\)\?$",
        r"एक CPU कैश का हिट अनुपात \1, कैश अभिगम समय \2 तथा मुख्य स्मृति मिस पेनल्टी \3 (सूत्र: \4) है। प्रभावी स्मृति अभिगम समय (EMAT) क्या है?",
        r"एकस्य CPU कैशस्य हिट्-अनुपातः \1, कैश-अभिगम-कालः \2, मुख्य-स्मृति-मिस्-दण्डः \3 (सूत्रम्: \4) अस्ति। प्रभावी स्मृति-अभिगम-कालः (EMAT) कः?",
    ),
    _r(
        rf"^If minimal DFAs for regular languages {_M} and {_M} have {_M} and {_M} states respectively, what is the tight upper bound on states in a DFA for {_M} \(product construction\)\?$",
        r"यदि नियमित भाषाओं \1 और \2 के न्यूनतम DFA में क्रमशः \3 और \4 अवस्थाएँ हैं, तो \5 के DFA (उत्पाद रचना) में अवस्थाओं की न्यूनतम ऊपरी सीमा क्या है?",
        r"यदि नियमित-भाषयोः \1 तथा \2 न्यूनतम-DFA मध्ये क्रमशः \3 तथा \4 अवस्थाः सन्ति, तर्हि \5 कृते DFA मध्ये अवस्थानां दृढा ऊर्ध्वसीमा का?",
    ),
    _r(
        rf"^In RSA key generation with primes {_M} and {_M}, compute the modulus {_M} and Euler's totient {_M}:$",
        r"अभाज्य संख्याओं \1 एवं \2 के साथ RSA कुंजी निर्माण में मापांक \3 तथा यूलर टोटिएंट \4 की गणना करें:",
        r"अभाज्य-संख्याभ्यां \1 तथा \2 सह RSA कुञ्जी-निर्माणे मापाङ्कं \3 यूलर-टोटिएण्टं \4 च गणयतु:",
    ),
    _r(
        rf"^Four processes arrive simultaneously at {_M} with CPU burst times {_C} ms\. What is the {_B} under non-preemptive {_B} scheduling\?$",
        r"चार प्रक्रियाएँ एक साथ \1 पर आती हैं जिनके CPU बर्स्ट समय \2 ms हैं। नॉन-प्रीएम्प्टिव \4 अनुसूचन के अंतर्गत \3 क्या है?",
        r"चतस्रः प्रक्रियाः युगपत् \1 काले आगच्छन्ति यासां CPU बर्स्ट-कालाः \2 ms सन्ति। अ-हस्तक्षेपकारी-\4-अनुसूचने \3 कः अस्ति?",
    ),
    _r(
        rf"^An unspanned database file has block size {_M} bytes, record size {_M} bytes, and {_M} records\. How many disk blocks are required\?$",
        r"एक अनस्पैन्ड (unspanned) डेटाबेस फ़ाइल में ब्लॉक आकार \1 बाइट्स, रिकॉर्ड आकार \2 बाइट्स तथा \3 रिकॉर्ड हैं। कितने डिस्क ब्लॉक आवश्यक होंगे?",
        r"एकायाम् अनस्पैन्ड्-दत्तांशकोश-सञ्चिकायां खण्ड-परिमाणं \1 बाइट्, अभिलेख-परिमाणं \2 बाइट्, तथा \3 अभिलेखाः सन्ति। कति डिस्क-खण्डाः आवश्यकाः?",
    ),
    _r(
        rf"^A storage server combines {_M} identical {_M} drives in a {_B} array\. What is the total usable storage capacity\?$",
        r"एक संग्रहण सर्वर \3 सरणी में \1 समान \2 ड्राइव को संयोजित करता है। कुल उपयोगी संग्रहण क्षमता क्या है?",
        r"एकः सञ्चय-सर्वरः \3 सरण्यां \1 समानानि \2 ड्राइवानि संयोजयति। कुल-उपयोगी सञ्चय-क्षमता का?",
    ),
    _r(
        rf"^If {_M}, {_M}, and {_M}, compute {_M}:$",
        r"यदि \1, \2 और \3 हों, तो \4 की गणना करें:",
        r"यदि \1, \2, \3 च स्युः, तर्हि \4 गणयतु:",
    ),
    _r(
        rf"^A decision-tree node holds {_C} positive and {_C} negative examples\. Compute its {_B} {_M} \(bits\):$",
        r"एक निर्णय-वृक्ष (decision-tree) नोड में \1 धनात्मक एवं \2 ऋणात्मक उदाहरण हैं। इसकी \3 \4 (बिट्स में) की गणना करें:",
        r"एकस्मिन् निर्णय-वृक्ष-नोडे \1 धनात्मकानि \2 ऋणात्मकानि च उदाहरणानि सन्ति। अस्य \3 \4 (बिट्स मध्ये) गणयतु:",
    ),
    _r(
        rf"^Using the Master Theorem, solve the recurrence {_M}:$",
        r"मास्टर प्रमेय का उपयोग कर पुनरावृत्ति संबंध \1 को हल करें:",
        r"मास्टर-प्रमेयेण पुनरावृत्ति-सम्बन्धं \1 समाधत्स्व:",
    ),
    _r(
        rf"^Apply translation by {_M} then {_M} clockwise rotation to point {_M}:$",
        r"बिन्दु \3 पर \1 का स्थानांतरण (translation) तथा तत्पश्चात \2 दक्षिणावर्त घूर्णन लागू करें:",
        r"बिन्दौ \3 प्रथमं \1 स्थानान्तरणं ततः \2 दक्षिणावर्त-घूर्णनं प्रयुञ्ज्यताम्:",
    ),
    _r(
        rf"^An x-direction shear with factor {_M} maps point {_M} to:$",
        r"गुणांक \1 वाला x-दिशा अपरूपण (shear) बिन्दु \2 को किस बिन्दु पर प्रतिचित्रित करता है?",
        r"गुणकेन \1 युक्तम् x-दिशा-अपरूपणं बिन्दुं \2 कुत्र प्रतिचित्रयति?",
    ),
    _r(
        rf"^What symbolic permission string corresponds to the Unix command {_C}\?$",
        r"यूनिक्स कमांड \1 के संगत प्रतीकात्मक अनुमति स्ट्रिंग (symbolic permission string) क्या है?",
        r"यूनिक्स्-आदेशस्य \1 अनुरूपं प्रतीकात्मक-अनुमति-सूत्रं किम् अस्ति?",
    ),
    _r(
        rf"^Minimal DFAs {_M} \((\$\d+\$) states\) and {_M} \((\$\d+\$) states\) accept regular languages {_M}\. What is the worst-case state count of the product DFA for union {_M}\?$",
        r"न्यूनतम DFA \1 (\2 अवस्थाएँ) और \3 (\4 अवस्थाएँ) नियमित भाषाएँ \5 स्वीकारते हैं। संघ \6 के उत्पाद DFA में निकृष्टतम स्थिति अवस्था संख्या क्या है?",
        r"न्यूनतम-DFA \1 (\2 अवस्थाः) तथा \3 (\4 अवस्थाः) नियमित-भाषाः \5 स्वीकुर्वन्ति। सङ्घस्य \6 उत्पाद-DFA मध्ये निकृष्टतम-अवस्था-संख्या का?",
    ),
    _r(
        rf"^Minimal DFAs {_M} \((\$\d+\$) states\) and {_M} \((\$\d+\$) states\) accept regular languages {_M}\. What is the worst-case state count of the product DFA for set difference {_M}\?$",
        r"न्यूनतम DFA \1 (\2 अवस्थाएँ) और \3 (\4 अवस्थाएँ) नियमित भाषाएँ \5 स्वीकारते हैं। समुच्चय अंतर \6 के उत्पाद DFA में निकृष्टतम स्थिति अवस्था संख्या क्या है?",
        r"न्यूनतम-DFA \1 (\2 अवस्थाः) तथा \3 (\4 अवस्थाः) नियमित-भाषाः \5 स्वीकुर्वन्ति। समुच्चय-अन्तरस्य \6 उत्पाद-DFA मध्ये निकृष्टतम-अवस्था-संख्या का?",
    ),
    _r(
        rf"^Compare {_B} and {_B} accurately:$",
        r"\1 तथा \2 की सटीक तुलना करें:",
        r"\1 तथा \2 अनयोः सम्यक् तुलनां करोतु:",
    ),
    _r(
        rf"^Compare worst-case time complexity & property of {_B} vs {_B}:$",
        r"\1 बनाम \2 की निकृष्टतम-स्थिति समय जटिलता एवं गुणों की तुलना करें:",
        r"\1 बनाम \2 अनयोः निकृष्टतम-काल-जटिलतायाः गुणानाञ्च तुलनां करोतु:",
    ),
    _r(
        rf"^Match {_B} and {_B} with their exact properties:$",
        r"\1 तथा \2 का उनके सटीक गुणों के साथ मिलान करें:",
        r"\1 तथा \2 अनयोः तेषां शुद्ध-गुणैः सह मेलनं करोतु:",
    ),
    _r(
        rf"^In Q-learning with {_M}, {_M}, current {_M}, reward {_M}, and {_M}, compute the updated {_M}:$",
        r"Q-लर्निंग में \1, \2, वर्तमान \3, पुरस्कार \4 तथा \5 के साथ अद्यतन \6 की गणना करें:",
        r"Q-अधिगमे \1, \2, वर्तमान \3, पारितोषिक \4, तथा \5 इत्येतैः अद्यतनं \6 गणयतु:",
    ),
    _r(
        rf"^A 2D convolution layer receives input width {_M}, kernel size {_M}, padding {_M}, and stride {_M}\. What is the output spatial width\?$",
        r"एक 2D संवलन (convolution) परत को निवेश चौड़ाई \1, कर्नल आकार \2, पैडिंग \3 तथा स्ट्राइड \4 प्राप्त होता है। निर्गत स्थानिक चौड़ाई क्या है?",
        r"एकं 2D संवलन-स्तरं निवेश-विस्तारं \1, कर्नल-परिमाणं \2, पैडिङ्ग \3, स्ट्राइड् \4 च प्राप्नोति। निर्गत-स्थानिक-विस्तारः कः?",
    ),
    _r(
        rf"^A paged memory system has TLB lookup {_M}, RAM access {_M}, and TLB hit ratio {_M}\. Compute EMAT \(single-level page table\):$",
        r"एक पेज्ड स्मृति प्रणाली में TLB खोज समय \1, RAM अभिगम समय \2 तथा TLB हिट अनुपात \3 है। एक-स्तरीय पृष्ठ तालिका हेतु EMAT की गणना करें:",
        r"एकस्यां पृष्ठ-स्मृति-प्रणाल्यां TLB-अन्वेषणं \1, RAM-अभिगमः \2, TLB-हिट्-अनुपातः \3 च सन्ति। एकस्तरीय-पृष्ठ-तालिकायाः EMAT गणयतु:",
    ),
    _r(
        rf"^In a CSMA/CD LAN of length {_M}, link rate {_M}, and signal speed {_M}, find the {_B} {_M} \(in bytes\):$",
        r"लंबाई \1, लिंक दर \2 तथा सिग्नल वेग \3 वाले CSMA/CD LAN में \4 \5 (बाइट्स में) ज्ञात करें:",
        r"दीर्घतायां \1, लिङ्क-वेगे \2, संकेत-वेगे \3 च युक्ते CSMA/CD LAN मध्ये \4 \5 (बाइट्स मध्ये) अन्विष्यताम्:",
    ),
    _r(
        rf"^Given fuzzy membership values {_M} and {_M}, compute {_M}:$",
        r"दिए गए फ़ज़ी सदस्यता मानों \1 एवं \2 के लिए \3 की गणना करें:",
        r"दत्ताभ्यां फज़ी-सदस्यता-मानाभ्यां \1 तथा \2 कृते \3 गणयतु:",
    ),
    _r(
        rf"^A binary classifier yields {_C}, {_C}, and {_C}\. Compute its harmonic-mean {_B}:$",
        r"एक द्विआधारी वर्गीकरक (binary classifier) \1, \2 और \3 देता है। इसका हरात्मक माध्य \4 ज्ञात करें:",
        r"एकः द्विआधारी-वर्गीकरकः \1, \2, \3 च ददाति। अस्य हरात्मक-माध्यं \4 गणयतु:",
    ),
    _r(
        rf"^A system has a {_M}-bit virtual address space, {_M} page size, and {_M}-byte page table entries\. Find the size of a single-level page table:$",
        r"एक प्रणाली में \1-बिट आभासी पता स्थान, \2 पृष्ठ आकार तथा \3-बाइट पृष्ठ तालिका प्रविष्टियाँ हैं। एक-स्तरीय पृष्ठ तालिका का आकार ज्ञात करें:",
        r"एकस्यां प्रणाल्यां \1-बिट्-आभासी-सङ्केत-स्थानं, \2 पृष्ठ-परिमाणं, \3-बाइट्-पृष्ठ-तालिका-प्रविष्टयश्च सन्ति। एकस्तरीय-पृष्ठ-तालिकायाः परिमाणम् अन्विष्यताम्:",
    ),
    _r(
        rf"^A disk arm starts at cylinder {_C} and services queue {_C} using {_B} scheduling\. Calculate the total cylinder head movement:$",
        r"एक डिस्क आर्म सिलेंडर \1 से प्रारंभ कर \3 अनुसूचन द्वारा कतार \2 की सेवा करता है। कुल सिलेंडर हेड संचलन की गणना करें:",
        r"एकः डिस्क-बाहुः सिलिण्डर् \1 तः आरभ्य \3 अनुसूचनेन पंक्तिं \2 सेवते। कुल-सिलिण्डर्-शीर्ष-चलनं गणयतु:",
    ),
    _r(
        rf"^A static hash file holds {_M} records across {_M} buckets, each with capacity {_M} records\. What is its load factor {_M}\?$",
        r"एक स्थैतिक हैश फ़ाइल \2 बकेट्स में \1 रिकॉर्ड रखती है, जहाँ प्रत्येक बकेट की क्षमता \3 रिकॉर्ड है। इसका लोड कारक \4 क्या है?",
        r"एका स्थैतिक-हैश-सञ्चिका \2 पात्रेषु \1 अभिलेखान् धारयति, प्रत्येकस्य पात्रस्य क्षमता \3 अभिलेखाः सन्ति। अस्याः भार-कारकः \4 कः?",
    ),
    _r(
        rf"^A noisy channel has bandwidth {_M} and linear signal-to-noise ratio {_M}\. Compute the maximum Shannon capacity {_M}:$",
        r"एक रवयुक्त चैनल की बैंडविड्थ \1 तथा रैखिक सिग्नल-टू-नॉइज़ अनुपात \2 है। अधिकतम शैनन क्षमता \3 की गणना करें:",
        r"एकस्य रवयुक्त-माध्यमस्य विस्तारः \1 रैखिक-संकेत-रव-अनुपातः \2 च अस्ति। अधिकतम-शैनन-क्षमता \3 गणयतु:",
    ),
    _r(
        rf"^For single-bit error correction \(Hamming code\) protecting a {_M}-bit data word, what is the minimum number of parity bits {_M} required\?$",
        r"\1-बिट डेटा शब्द की एकल-बिट त्रुटि सुधार (हैमिंग कोड) सुरक्षा हेतु न्यूनतम कितने समता बिट्स \2 आवश्यक हैं?",
        r"\1-बिट्-दत्तांश-शब्दस्य एक-बिट्-त्रुटि-संशोधनाय (हैमिंग्-कूटः) न्यूनतमाः कति समता-बिटाः \2 आवश्यकाः?",
    ),
    _r(
        rf"^A diagnostic classifier has prior prevalence {_M}, sensitivity {_M}, and specificity {_M}\. Using Bayes' theorem, compute posterior {_M}:$",
        r"एक निदान वर्गीकरक की पूर्व व्यापकता \1, संवेदनशीलता \2 एवं विशिष्टता \3 है। बेयस प्रमेय द्वारा पश्च प्रायिकता \4 ज्ञात करें:",
        r"एकस्य निदान-वर्गीकरकस्य पूर्व-प्रचुरता \1, संवेदनशीलता \2, विशिष्टता \3 च सन्ति। बेयस-प्रमेयेण पश्च-प्रायिकतां \4 गणयतु:",
    ),
    _r(
        rf"^A connected undirected graph has {_M} vertices and {_M} edges\. How many edges does every {_B} contain, and how many edges are discarded\?$",
        r"एक संबद्ध अनिर्देशित ग्राफ में \1 शीर्ष एवं \2 कोर हैं। प्रत्येक \3 में कितनी कोर होती हैं और कितनी कोर हटाई जाती हैं?",
        r"एकस्मिन् सम्बद्धे अनिर्दिष्टे ग्राफे \1 शीर्षाणि \2 कोराश्च सन्ति। प्रत्येकस्मिन् \3 कति कोराः भवन्ति, कति च त्यज्यन्ते?",
    ),
    _r(
        rf"^A relation {_M} has {_M} attributes and exactly {_B} candidate key of size {_M}\. How many distinct {_B} exist for {_M}\?$",
        r"एक संबंध \1 में \2 गुण (attributes) और आकार \4 की ठीक \3 उम्मीदवार कुंजी (candidate key) है। \6 के लिए कितने भिन्न \5 विद्यमान हैं?",
        r"एकस्मिन् सम्बन्धे \1, \2 गुणाः \4 परिमाणस्य ठीकं \3 अभ्यर्थी-कुञ्जी च अस्ति। \6 कृते कति भिन्नाः \5 विद्यन्ते?",
    ),
    _r(
        rf"^Scaling point {_M} by {_M} followed by reflection across the {_M}-axis produces:$",
        r"बिन्दु \1 को \2 से स्केल करने के पश्चात \3-अक्ष के सापेक्ष परावर्तन से प्राप्त होता है:",
        r"बिन्दुं \1, \2 इत्यनेन विस्तार्य \3-अक्षे परावर्तनात् प्राप्तम्:",
    ),
    _r(
        rf"^A noiseless channel of bandwidth {_M} transmits {_M}-level digital signals\. Calculate the maximum Nyquist bit rate:$",
        r"बैंडविड्थ \1 वाला एक रवरहित चैनल \2-स्तरीय डिजिटल सिग्नल प्रसारित करता है। अधिकतम नाइक्विस्ट बिट दर की गणना करें:",
        r"विस्तारेण \1 युक्तं रवरहितं माध्यमं \2-स्तरीय-अङ्कीय-संकेतान् प्रेषयति। अधिकतम-नाइक्विस्ट्-बिट्-वेगं गणयतु:",
    ),
    _r(
        rf"^Compute the packet transmission delay {_M} to push a {_M}-byte packet onto a {_M} link:$",
        r"\3 लिंक पर \2-बाइट पैकेट भेजने हेतु पैकेट संचरण विलंब \1 की गणना करें:",
        r"\3 लिङ्के \2-बाइट्-संदेशपुटं प्रेषयितुं संचरण-विलम्बं \1 गणयतु:",
    ),
    _r(
        rf"^In a hash table of size {_M} using linear probing {_M}, key {_M} collides on probes {_M}\. Which slot index receives {_M} on probe {_M}\?$",
        r"रैखिक प्रोबिंग \2 वाली आकार \1 की हैश तालिका में कुंजी \3 प्रोब \4 पर टकराती है। प्रोब \6 पर \5 को कौन-सा स्लॉट सूचकांक मिलेगा?",
        r"रैखिक-प्रोबिंग् \2 युक्तायाम् आकार-\1-हैश-तालिकायां कुञ्जी \3 प्रोबे \4 संघट्टते। प्रोबे \6, \5 कस्मिन् स्लॉट-सूचकाङ्के स्थाप्यते?",
    ),
    _r(
        rf"^An ideal {_M}-stage uniform pipeline executes {_M} independent instructions \(no stalls\)\. Calculate the speedup {_M} over an unpipelined processor of identical stage sum:$",
        r"एक आदर्श \1-चरणी समान पाइपलाइन बिना रुकावट \2 स्वतंत्र निर्देश निष्पादित करती है। समान चरण योग वाले गैर-पाइप्ड प्रोसेसर की तुलना में त्वरण \3 की गणना करें:",
        r"एका आदर्श-\1-चरणा पाइपलाइन् बिना अवरोधेन \2 स्वतन्त्र-निर्देशान् निष्पादयति। समान-चरणयोग-अपाइप्ड-प्रोसेसरस्य अपेक्षया त्वरणं \3 गणयतु:",
    ),
    _r(
        rf"^What is the exact signed integer range representable in {_M}-bit {_B} binary arithmetic\?$",
        r"\1-बिट \2 द्विआधारी अंकगणित में निरूपित की जा सकने वाली सटीक चिह्नित पूर्णांक सीमा क्या है?",
        r"\1-बिट्-\2-द्विआधारी-गणिते निरूपणीयः शुद्धः चिह्नित-पूर्णांक-परिसरः कः?",
    ),
    _r(
        rf"^How many states are in the minimal DFA over {_M} accepting all strings whose {_B} match a fixed {_C} suffix\?$",
        r"\1 पर ऐसे सभी स्ट्रिंग स्वीकारने वाले न्यूनतम DFA में कितनी अवस्थाएँ होती हैं जिनका \2 एक निश्चित \3 प्रत्यय (suffix) से मेल खाता है?",
        r"\1 उपरि तानि सर्वाणि सूत्राणि स्वीकुर्वतः न्यूनतम-DFA मध्ये कति अवस्थाः सन्ति येषां \2 निश्चितेन \3 प्रत्ययेन सह मिलति?",
    ),
    _r(
        rf"^How many states are required in the {_B} accepting all binary strings whose numeric value is divisible by {_M} \(leading zeros allowed\)\?$",
        r"ऐसे सभी द्विआधारी स्ट्रिंग (अग्रणी शून्य अनुमत) स्वीकारने वाले \1 में कितनी अवस्थाएँ आवश्यक हैं जिनका संख्यात्मक मान \2 से विभाज्य हो?",
        r"तानि सर्वाणि द्विआधारी-सूत्राणि स्वीकुर्वति \1 कति अवस्थाः आवश्यकाः येषां संख्यामानं \2 इत्यनेन विभाज्यम्?",
    ),
    _r(
        rf"^For a game tree with branching factor {_M} and depth {_M}, compare worst-case Minimax leaf evaluations vs {_B} Alpha-Beta pruning \((\$.*?\$)\):$",
        r"शाखाकरण गुणक \1 और गहराई \2 वाले गेम ट्री के लिए निकृष्टतम मिनिमैक्स पत्ती मूल्यांकनों की तुलना \3 अल्फा-बीटा छँटाई (\4) से करें:",
        r"शाखा-गुणके \1 गभीरतायां \2 च युक्ते क्रीडा-वृक्षे निकृष्टतम-मिनिमैक्स-पत्र-मूल्याङ्कनानां तुलनां \3 अल्फा-बीटा-कर्तनेन (\4) करोतु:",
    ),
    _r(
        rf"^In Sliding Window \(W=(\d+)\) flow control with propagation-to-transmission ratio {_M}, compute maximum link utilization \(efficiency {_M}\):$",
        r"स्लाइडिंग विंडो (W=\1) प्रवाह नियंत्रण में संचरण-प्रसार अनुपात \2 के साथ अधिकतम लिंक उपयोग (दक्षता \3) की गणना करें:",
        r"स्लाइडिंग्-विण्डो (W=\1) प्रवाह-नियन्त्रणे प्रसार-संचरण-अनुपातेन \2 सह अधिकतम-लिङ्क-उपयोगं (दक्षता \3) गणयतु:",
    ),
    _r(
        rf"^In Stop-and-Wait flow control with propagation-to-transmission ratio {_M}, compute maximum link utilization \(efficiency {_M}\):$",
        r"स्टॉप-एंड-वेट प्रवाह नियंत्रण में प्रसार-संचरण अनुपात \1 के साथ अधिकतम लिंक उपयोग (दक्षता \2) की गणना करें:",
        r"स्टॉप्-एण्ड्-वेट् प्रवाह-नियन्त्रणे प्रसार-संचरण-अनुपातेन \1 सह अधिकतम-लिङ्क-उपयोगं (दक्षता \2) गणयतु:",
    ),
    _r(
        rf"^How many {_B} \(including network and broadcast\) belong to a single CIDR block with mask {_C} \(({_C}|`[^`]+`)\)\?$",
        r"मास्क \2 (\3) वाले एकल CIDR ब्लॉक में (नेटवर्क और ब्रॉडकास्ट सहित) कितने \1 आते हैं?",
        r"मास्क \2 (\3) युक्ते एकले CIDR खण्डे (जाल-प्रसारण-सहितं) कति \1 भवन्ति?",
    ),
    _r(
        rf"^An IPv4 subnet uses CIDR prefix {_C} \(mask {_C}\)\. How many {_B} are available \(excluding network and broadcast addresses\)\?$",
        r"एक IPv4 सबनेट CIDR उपसर्ग \1 (मास्क \2) का उपयोग करता है। नेटवर्क और ब्रॉडकास्ट पतों को छोड़कर कितने \3 उपलब्ध हैं?",
        r"एकं IPv4 उपजालं CIDR उपसर्गं \1 (मास्क \2) उपयुङ्क्ते। जाल-प्रसारण-सङ्केतौ त्यक्त्वा कति \3 उपलब्धाः?",
    ),
    _r(
        rf"^Relations {_M} \((\$\d+\$) tuples\) and {_M} \((\$\d+\$) tuples\) undergo a {_B} {_M} vs a {_B} {_M} \(where {_M} references non-null PK of {_M}\)\. What are the exact tuple counts\?$",
        r"संबंध \1 (\2 ट्यूपल) और \3 (\4 ट्यूपल) पर \5 \6 बनाम \7 \8 (जहाँ \9, \10 की नॉन-नल PK को संदर्भित करता है) करने पर सटीक ट्यूपल संख्याएँ क्या हैं?",
        r"सम्बन्धयोः \1 (\2 ट्यूपलाः) तथा \3 (\4 ट्यूपलाः) \5 \6 बनाम \7 \8 (यत्र \9, \10 इत्यस्य अरिक्तां PK सूचयति) कृते शुद्धाः ट्यूपल-संख्याः काः?",
    ),
    _r(
        rf"^In Banker's deadlock-avoidance algorithm, if process {_M} has {_C} and currently holds {_C} of resource {_M}, what is its remaining {_C}\?$",
        r"बैंकर गतिरोध-निवारण कलनविधि में, यदि प्रक्रिया \1 के पास अधिकतम \2 है और वर्तमान में संसाधन \4 की \3 इकाईयाँ हैं, तो उसकी शेष \5 क्या है?",
        r"बैंकर-गतिरोध-निवारण-कलनविधौ, यदि प्रक्रियायाः \1 अधिकतमं \2 अस्ति तथा सा संसाधनस्य \4, \3 धारयति, तर्हि तस्याः अवशिष्टा \5 का?",
    ),
    _r(
        rf"^What is the exact information-theoretic {_B} {_M} on worst-case comparisons required to sort {_M} distinct elements via any comparison-based algorithm\?$",
        r"किसी भी तुलना-आधारित कलनविधि से \3 भिन्न तत्वों को क्रमबद्ध करने में आवश्यक निकृष्टतम तुलनाओं पर सटीक सूचना-सैद्धान्तिक \1 \2 क्या है?",
        r"कया अपि तुलना-आधारित-कलनविधिना \3 भिन्नानि तत्त्वानि क्रमयितुं आवश्यक-निकृष्टतम-तुलनासु शुद्धः सूचना-सैद्धान्तिकः \1 \2 कः?",
    ),
    _r(
        rf"^A machine has {_M} of physical RAM partitioned into {_M} page frames\. How many physical frames exist\?$",
        r"एक मशीन में \1 भौतिक RAM को \2 पृष्ठ फ्रेमों में विभाजित किया गया है। कुल कितने भौतिक फ्रेम हैं?",
        r"एकस्मिन् यन्त्रे \1 भौतिकी RAM, \2 पृष्ठ-फ्रेमेषु विभक्ता अस्ति। कति भौतिक-फ्रेमाः सन्ति?",
    ),
    _r(
        rf"^What is the maximum number of nodes in a binary tree of edge-height {_M} \(root at height (\d+)\)\?$",
        r"कोर-ऊँचाई \1 वाले द्विआधारी वृक्ष (मूल की ऊँचाई \2) में अधिकतम कितने नोड हो सकते हैं?",
        r"कोर-उच्चता \1 युक्तस्य द्विआधारी-वृक्षस्य (मूलम् उच्चतायां \2) अधिकतमाः कति नोडाः भवन्ति?",
    ),
    _r(
        rf"^How many distinct minterms exist in the canonical Sum-of-Products \(SOP\) form for a Boolean function of {_M} variables\?$",
        r"\1 चरों वाले बूलियन फलन के विहित गुणनफलों का योग (SOP) रूप में कितने भिन्न मिन्टर्म विद्यमान हैं?",
        r"\1 चराणां बूलियन्-फलनस्य विहित-गुणनफल-योग-(SOP)-रूपे कति भिन्नाः मिण्टर्माः विद्यन्ते?",
    ),
    _r(
        rf"^Borrowing {_M} host bit\(s\) from a {_C} IPv4 network creates equal subnets of prefix {_C}\. How many subnets and usable hosts per subnet result\?$",
        r"\2 IPv4 नेटवर्क से \1 होस्ट बिट उधार लेने पर उपसर्ग \3 के समान सबनेट बनते हैं। कुल कितने सबनेट तथा प्रति सबनेट कितने उपयोगी होस्ट बनेंगे?",
        r"\2 IPv4 जालात् \1 होस्ट्-बिटानां ग्रहणात् उपसर्गस्य \3 समानानि उपजालानि जायन्ते। कति उपजालानि प्रति-उपजालं च कति उपयोगिनः होस्टाः भवन्ति?",
    ),
    _r(
        rf"^What is the {_B} number of nodes required in an AVL tree of height {_M} \(root at height (\d+), {_M}\)\?$",
        r"ऊँचाई \2 (मूल ऊँचाई \3, \4) वाले AVL वृक्ष में आवश्यक नोड्स की \1 संख्या क्या है?",
        r"उच्चता \2 (मूल-उच्चता \3, \4) युक्ते AVL वृक्षे आवश्यकानां नोडानां \1 संख्या का?",
    ),
    _r(
        rf"^Which statement accurately describes {_B}\?$",
        r"कौन-सा कथन \1 का सटीक वर्णन करता है?",
        r"कतमं कथनं \1 सम्यक् वर्णयति?",
    ),
    _r(
        rf"^Which condition uniquely defines {_B} in relational database systems\?$",
        r"संबंधपरक डेटाबेस प्रणालियों में कौन-सी शर्त \1 को विशिष्ट रूप से परिभाषित करती है?",
        r"सम्बन्धपरक-दत्तांशकोश-प्रणालीषु का शर्त \1 विशिष्टं परिभाषयति?",
    ),
    _r(
        rf"^A C program executes {_M} consecutive {_C} system calls unconditionally with no branching\. How many {_B} and {_B} are created\?$",
        r"एक C प्रोग्राम बिना किसी ब्रांचिंग के लगातार \1 बार \2 सिस्टम कॉल निष्पादित करता है। कितने \3 एवं \4 निर्मित होते हैं?",
        r"एकः C क्रमादेशः विना शाखया निरन्तरं \1 वारं \2 तन्त्र-आह्वानानि निष्पादयति। कति \3 तथा \4 निर्मीयन्ते?",
    ),
    _r(
        rf"^Over {_M}, what is the exact minimal state count of a {_B} vs {_B} accepting strings where the {_B} is {_C}\?$",
        r"\1 पर ऐसे स्ट्रिंग स्वीकारने वाले \2 बनाम \3 की न्यूनतम अवस्था संख्या क्या है जहाँ \4, \5 है?",
        r"\1 उपरि तानि सूत्राणि स्वीकुर्वतः \2 बनाम \3 इत्यस्य न्यूनतम-अवस्था-संख्या का यत्र \4, \5 अस्ति?",
    ),
    _r(
        rf"^In software design quality ranking \(strongest to weakest\), {_B} is defined as:$",
        r"सॉफ्टवेयर डिज़ाइन गुणवत्ता क्रम (सर्वश्रेष्ठ से सबसे दुर्बल) में \1 को किस प्रकार परिभाषित किया जाता है?",
        r"सॉफ्टवेयर-अभिकल्प-गुणवत्ता-क्रमे (श्रेष्ठात् दुर्बलतमं यावत्) \1 कथं परिभाष्यते?",
    ),
    _r(
        rf"^On a finite set of {_M} elements, how many {_B} binary relations and {_B} binary relations exist respectively \(as powers of (\d+)\)\?$",
        r"\1 तत्वों के परिमित समुच्चय पर क्रमशः कितने \2 द्विआधारी संबंध तथा \3 द्विआधारी संबंध (\4 की घातों के रूप में) विद्यमान हैं?",
        r"\1 तत्त्वानां परिमित-समुच्चये क्रमशः कति \2 द्विआधारी-सम्बन्धाः तथा \3 द्विआधारी-सम्बन्धाः (\4 इत्यस्य घातरूपेण) विद्यन्ते?",
    ),
]

# ---------------------------------------------------------------------------
# 2. PHYSICS STEM TEMPLATES (covers all 125/125 unique skeletons = 100%)
# ---------------------------------------------------------------------------
PHYSICS_STEM_RULES: List[TemplateRule] = [
    _r(
        rf"^Two identical masses {_M} are attached to walls by springs {_M} and coupled by a middle spring {_M}\. What is the antisymmetric \(higher\) normal mode frequency {_M}\?$",
        r"दो समान द्रव्यमान \1 दीवारों से स्प्रिंग \2 द्वारा जुड़े हैं तथा मध्य स्प्रिंग \3 से युग्मित हैं। प्रतिसममित (उच्चतर) प्रसामान्य विधा आवृत्ति \4 क्या है?",
        r"द्वौ समानौ द्रव्यमानौ \1 भित्तिभ्यः स्प्रिङ्गैः \2 बद्धौ मध्य-स्प्रिङ्गेन \3 युग्मितौ च स्तः। प्रतिसममित-उच्चतर-प्रसामान्य-विधा-आवृत्तिः \4 का?",
    ),
    _r(
        rf"^A reversible Carnot engine operates between {_M} and {_M}\. What is its thermal efficiency {_M}\?$",
        r"एक उत्क्रमणीय कार्नोट इंजन \1 और \2 के बीच कार्य करता है। इसकी ऊष्मीय दक्षता \3 क्या है?",
        r"एकम् उत्क्रमणीयं कार्नोट्-यन्त्रं \1 तथा \2 मध्ये कार्यं करोति। अस्य ऊष्मीय-दक्षता \3 का?",
    ),
    _r(
        rf"^A cubic crystal has lattice parameter {_M}\. Calculate the interplanar spacing {_M}:$",
        r"एक घनीय क्रिस्टल का जालक प्राचल \1 है। अंतरातलीय दूरी \2 की गणना करें:",
        r"एकस्य घनीय-स्फटिकस्य जालक-प्राचलः \1 अस्ति। अन्तरतलीय-अन्तरालं \2 गणयतु:",
    ),
    _r(
        rf"^For the rigid rotor with {_M}, compute the rotational Raman Stokes shift for {_M}:$",
        r"\1 वाले दृढ़ घूर्णी अणु के लिए \2 हेतु घूर्णी रमन स्टोक्स विस्थापन की गणना करें:",
        r"\1 युक्तस्य दृढ-घूर्णकस्य कृते \2 हेतोः घूर्णन-रमन्-स्टोक्स्-विस्थापनं गणयतु:",
    ),
    _r(
        rf"^A system has two energy levels: {_M} \(degeneracy {_M}\) and {_M} \(degeneracy {_M}\)\. At {_M}, find the average energy {_M}:$",
        r"एक निकाय में दो ऊर्जा स्तर हैं: \1 (अपभ्रष्टता \2) तथा \3 (अपभ्रष्टता \4)। \5 पर औसत ऊर्जा \6 ज्ञात करें:",
        r"एकस्मिन् निकाये द्वौ ऊर्जा-स्तरौ स्तः: \1 (अपभ्रष्टता \2) तथा \3 (अपभ्रष्टता \4)। \5 काले मध्यमाम् ऊर्जां \6 अन्विष्यताम्:",
    ),
    _r(
        rf"^Taking {_M}, estimate the nuclear radius {_M} of a nucleus with mass number {_M}:$",
        r"\1 लेकर द्रव्यमान संख्या \3 वाले नाभिक की त्रिज्या \2 का अनुमान लगाएँ:",
        r"\1 गृहीत्वा द्रव्यमान-संख्या-\3-नाभिकस्य त्रिज्याम् \2 अनुमिनोतु:",
    ),
    _r(
        rf"^An endothermic nuclear reaction has {_M} with projectile mass {_M} u hitting a stationary target of mass {_M} u\. Find the lab threshold kinetic energy {_M}:$",
        r"एक ऊष्माशोषी नाभिकीय अभिक्रिया का \1 है जिसमें प्रक्षेप्य द्रव्यमान \2 u, स्थिर लक्ष्य द्रव्यमान \3 u से टकराता है। प्रयोगशाला देहली गतिज ऊर्जा \4 ज्ञात करें:",
        r"एकायाः ऊष्माशोषी-नाभिकीय-अभिक्रियायाः \1 अस्ति यत्र प्रक्षेप्य-द्रव्यमानं \2 u स्थिर-लक्ष्यं \3 u ताडयति। प्रयोगशाला-देहली-गतिज-ऊर्जां \4 गणयतु:",
    ),
    _r(
        rf"^Using {_M}, estimate the Coulomb repulsion energy term {_M} in the semi-empirical mass formula for {_M}:$",
        r"\1 का उपयोग कर \3 के लिए अर्ध-आनुभविक द्रव्यमान सूत्र में कूलॉम प्रतिकर्षण ऊर्जा पद \2 का अनुमान लगाएँ:",
        r"\1 उपयुज्य \3 कृते अर्धानुभविक-द्रव्यमान-सूत्रे कूलॉम-प्रतिकर्षण-ऊर्जा-पदम् \2 अनुमिनोतु:",
    ),
    _r(
        rf"^A rigid diatomic molecule has rotational constant {_M}\. Compute the wavenumber of the pure rotational IR absorption line {_M}:$",
        r"एक दृढ़ द्विपरमाणुक अणु का घूर्णी स्थिरांक \1 है। शुद्ध घूर्णी अवरक्त (IR) अवशोषण रेखा \2 की तरंगसंख्या ज्ञात करें:",
        r"एकस्य दृढ-द्विपरमाणुक-अणोः घूर्णन-स्थिराङ्कः \1 अस्ति। शुद्ध-घूर्णन-IR-अवशोषण-रेखायाः \2 तरङ्गसंख्यां गणयतु:",
    ),
    _r(
        rf"^Find the magnetic field at the center of a circular coil of {_M} turns, radius {_M}, carrying current {_M}:$",
        r"\1 फेरों, त्रिज्या \2 तथा धारा \3 प्रवाहित करने वाली वृत्ताकार कुंडली के केंद्र पर चुम्बकीय क्षेत्र ज्ञात करें:",
        r"\1 आवर्तान्, त्रिज्यां \2, धारां \3 च वहन्त्याः वृत्ताकार-कुण्डल्याः केन्द्रे चुम्बकीय-क्षेत्रम् अन्विष्यताम्:",
    ),
    _r(
        rf"^X-rays of wavelength {_M} undergo order {_M} Bragg reflection from planes with spacing {_M}\. Find the glancing angle {_M}:$",
        r"तरंगदैर्ध्य \1 की X-किरणें दूरी \3 वाले तलों से कोटि \2 का ब्रैग परावर्तन दर्शाती हैं। स्पर्शी कोण \4 ज्ञात करें:",
        r"तरङ्गदैर्ध्यस्य \1 X-किरणाः अन्तराल-\3-तलेभ्यः \2 कोटेः ब्रैग-परावर्तनं दर्शयन्ति। स्पर्शकोणम् \4 अन्विष्यताम्:",
    ),
    _r(
        rf"^A point charge {_M} is placed at distance {_M} from an infinite grounded conducting plane\. What is the magnitude of the attractive force on the charge\?$",
        r"एक बिन्दु आवेश \1 अनन्त भू-संपर्कित चालक तल से दूरी \2 पर स्थित है। आवेश पर आकर्षक बल का परिमाण क्या है?",
        r"एकः बिन्दु-आवेशः \1 अनन्त-भूसम्पर्कित-चालक-तलात् \2 दूरत्वे स्थितः। आवेशे आकर्षण-बलस्य परिमाणं किम्?",
    ),
    _r(
        rf"^If {_M} and independent relative errors are {_M} and {_M}, what is the combined standard uncertainty {_M}\?$",
        r"यदि \1 तथा स्वतंत्र सापेक्ष त्रुटियाँ \2 एवं \3 हैं, तो संयुक्त मानक अनिश्चितता \4 क्या है?",
        r"यदि \1 तथा स्वतन्त्राः सापेक्ष-त्रुटयः \2 एवं \3 सन्ति, तर्हि संयुक्ता मानक-अनिश्चितता \4 का?",
    ),
    _r(
        rf"^What is the hexadecimal equivalent of the decimal integer {_M} \(binary {_C}\)\?$",
        r"दशमलव पूर्णांक \1 (द्विआधारी \2) का षोडशआधारी (hexadecimal) समतुल्य क्या है?",
        r"दशमलव-पूर्णाङ्कस्य \1 (द्विआधारी \2) षोडशआधारी-समतुल्यं किम्?",
    ),
    _r(
        rf"^A BCS superconductor has {_M} for isotopic mass {_M} u\. Assuming isotope exponent {_M}, find {_M} for {_M} u:$",
        r"एक BCS अतिचालक में समस्थानिक द्रव्यमान \2 u के लिए \1 है। समस्थानिक घातांक \3 मानते हुए \5 u के लिए \4 ज्ञात करें:",
        r"एकस्मिन् BCS अतिचालके समस्थानिक-द्रव्यमानाय \2 u कृते \1 अस्ति। समस्थानिक-घाताङ्कं \3 मत्वा \5 u कृते \4 अन्विष्यताम्:",
    ),
    _r(
        rf"^In a 1D infinite square well with ground-state energy {_M}, what is the photon energy emitted during a transition from {_M} to {_M}\?$",
        r"आद्य-अवस्था ऊर्जा \1 वाले 1D अनन्त वर्ग विभव कूप में \2 से \3 संक्रमण के दौरान उत्सर्जित फोटॉन ऊर्जा क्या है?",
        r"आद्य-अवस्था-ऊर्जा-\1-युक्ते 1D अनन्त-वर्ग-कूपे \2 तः \3 संक्रमणसमये उत्सर्जित-फोटॉन्-ऊर्जा का?",
    ),
    _r(
        rf"^An electron is accelerated from rest through a potential difference {_M}\. Estimate its de Broglie wavelength \(({_M}|[^)]+)\):$",
        r"एक इलेक्ट्रॉन को विराम से विभवांतर \1 से त्वरित किया जाता है। इसकी दे ब्रॉग्ली तरंगदैर्ध्य (\2) का अनुमान लगाएँ:",
        r"एकः इलेक्ट्रॉन् विरामात् विभवान्तरेण \1 त्वरितः। अस्य दे-ब्रॉग्ली-तरङ्गदैर्ध्यम् (\2) अनुमिनोतु:",
    ),
    _r(
        rf"^What is the Laplace transform {_M} for {_M}\?$",
        r"\2 के लिए लाप्लास रूपांतरण \1 क्या है?",
        r"\2 कृते लाप्लास-रूपान्तरणं \1 किम्?",
    ),
    _r(
        rf"^A particle executes a symmetric 1D random walk taking {_M} independent steps of length {_M}\. What is its root-mean-square displacement {_M}\?$",
        r"एक कण लंबाई \2 के \1 स्वतंत्र कदमों वाली सममित 1D यादृच्छिक चाल चलता है। इसका वर्ग-माध्य-मूल विस्थापन \3 क्या है?",
        r"एकः कणः दीर्घतायाः \2, \1 स्वतन्त्र-पदैः सममितां 1D यादृच्छिक-गतिं करोति। अस्य वर्ग-माध्य-मूल-विस्थापनं \3 किम्?",
    ),
    _r(
        rf"^A linear dielectric \({ _M }\) sustains a uniform electric field {_M}\. What is its electrostatic energy density {_M}\?$",
        r"एक रैखिक परावैद्युत (\1) एकसमान विद्युत क्षेत्र \2 सहन करता है। इसका स्थिरवैद्युत ऊर्जा घनत्व \3 क्या है?",
        r"एकः रैखिक-परावैद्युतः (\1) एकसमानं विद्युत्-क्षेत्रं \2 धारयति। अस्य स्थिरवैद्युत-ऊर्जा-घनत्वं \3 किम्?",
    ),
    _r(
        rf"^A radioactive sample with half-life {_M} initially contains {_M}\. How much remains after {_M}\?$",
        r"अर्ध-आयु \1 वाले एक रेडियोधर्मी नमूने में प्रारंभ में \2 है। \3 के बाद कितना शेष बचेगा?",
        r"अर्ध-आयुषः \1 रेडियोधर्मी-प्रतिदर्शे प्रारम्भे \2 अस्ति। \3 पश्चात् कियत् अवशिष्यते?",
    ),
    _r(
        rf"^A particle sits in a 2D square infinite potential well of side {_M} with {_M}\. For quantum numbers {_M}, what is its energy in units of {_M}\?$",
        r"एक कण भुजा \1 और \2 वाले 2D वर्ग अनन्त विभव कूप में स्थित है। क्वांटम संख्याओं \3 के लिए \4 की इकाइयों में इसकी ऊर्जा क्या है?",
        r"एकः कणः भुजायाः \1 तथा \2 युक्तस्य 2D वर्ग-अनन्त-कूपस्य अन्तः अस्ति। क्वाण्टम्-संख्याभ्यः \3 कृते \4 एककेषु अस्य ऊर्जा का?",
    ),
    _r(
        rf"^Using Moseley's law \(({_M})\), estimate the {_M} X-ray photon energy for element {_M}:$",
        r"मोज़ले के नियम (\1) का उपयोग कर तत्व \3 हेतु \2 X-किरण फोटॉन ऊर्जा का अनुमान लगाएँ:",
        r"मोज़ले-नियमेन (\1) तत्त्वाय \3 कृते \2 X-किरण-फोटॉन्-ऊर्जां अनुमिनोतु:",
    ),
    _r(
        rf"^Evaluate the definite integral {_M}, where {_M} is the Legendre polynomial of degree {_M}:$",
        r"निश्चित समाकलन \1 का मान ज्ञात करें, जहाँ \2 घात \3 का लेजेंड्रे बहुपद है:",
        r"निश्चित-समाकलनस्य \1 मानं गणयतु, यत्र \2 घातस्य \3 लेजेण्ड्रे-बहुपदम् अस्ति:",
    ),
    _r(
        rf"^A Binomial distribution has {_M} trials and success probability {_M}\. What is its standard deviation {_M}\?$",
        r"एक द्विपद बंटन में \1 परीक्षण तथा सफलता प्रायिकता \2 है। इसका मानक विचलन \3 क्या है?",
        r"एकस्मिन् द्विपद-बण्टने \1 परीक्षणानि सफलता-प्रायिकता \2 च सन्ति। अस्य मानक-विचलनं \3 किम्?",
    ),
    _r(
        rf"^An astable (\d+) timer uses {_M}, {_M}, and {_M}\. Estimate its oscillation frequency {_M}:$",
        r"एक अस्थिर \1 टाइमर \2, \3 और \4 का उपयोग करता है। इसकी दोलन आवृत्ति \5 का अनुमान लगाएँ:",
        r"एकः अस्थिरः \1 समयगणकः \2, \3, \4 च उपयुङ्क्ते। अस्य दोलन-आवृत्तिम् \5 अनुमिनोतु:",
    ),
    _r(
        rf"^Using Simpson's (\d+)/(\d+) rule with (\d+) subintervals \({ _M }\) on {_M}, approximate {_M}:$",
        r"\5 पर \3 उप-अंतरालों (\4) के साथ सिम्पसन \1/\2 नियम द्वारा \6 का सन्निकट मान ज्ञात करें:",
        r"\5 उपरि \3 उपान्तराणां (\4) सिम्पसन्-\1/\2-नियमेन \6 आसन्न-मानं गणयतु:",
    ),
    _r(
        rf"^Calculate the skin depth {_M} for an EM wave of frequency {_M} in a non-magnetic conductor with conductivity {_M}:$",
        r"चालकता \3 वाले अचुम्बकीय चालक में आवृत्ति \2 की विद्युतचुम्बकीय तरंग हेतु त्वचा गहराई (skin depth) \1 ज्ञात करें:",
        r"चालकत्वे \3 युक्ते अचुम्बकीय-चालके आवृत्तेः \2 विद्युत्चुम्बकीय-तरङ्गस्य त्वचा-गभीरतां \1 गणयतु:",
    ),
    _r(
        rf"^A diatomic molecule of masses {_M} u vibrates at {_M}\. Upon isotopic substitution to {_M} u, what is the new fundamental frequency\?$",
        r"द्रव्यमान \1 u वाला द्विपरमाणुक अणु \2 पर कंपन करता है। समस्थानिक प्रतिस्थापन \3 u पर नई मूल आवृत्ति क्या होगी?",
        r"द्रव्यमानस्य \1 u द्विपरमाणुक-अणुः \2 उपरि कम्पते। समस्थानिक-प्रतिस्थापने \3 u कृते नवा मूलावृत्तिः का?",
    ),
    _r(
        rf"^Calculate the Landé {_M}-factor for the atomic term {_M}:$",
        r"परमाण्वीय पद \2 के लिए लांडे \1-गुणांक की गणना करें:",
        r"परमाण्वीय-पदाय \2 कृते लाण्डे-\1-गुणकं गणयतु:",
    ),
    _r(
        rf"^For the real symmetric matrix {_M}, what is the larger eigenvalue {_M}\?$",
        r"वास्तविक सममित आव्यूह \1 के लिए बड़ा आइगेनमान \2 क्या है?",
        r"वास्तविक-सममित-आव्यूहस्य \1 बृहत्तरम् आइगेन्-मानं \2 किम्?",
    ),
    _r(
        rf"^What is the voltage resolution \(LSB step size\) of a {_M}-bit DAC with reference voltage {_M}\?$",
        r"संदर्भ वोल्टता \2 वाले \1-बिट DAC का वोल्टता विभेदन (LSB चरण आकार) क्या है?",
        r"सन्दर्भ-वोल्टता-\2-युक्तस्य \1-बिट्-DAC इत्यस्य वोल्टता-विभेदनं (LSB) किम्?",
    ),
    _r(
        rf"^An air-filled rectangular waveguide has dimensions {_M} and {_M}\. What is the cutoff frequency {_M} for the {_M} mode\?$",
        r"एक वायु-भरे आयताकार तरंगपथक के आयाम \1 एवं \2 हैं। \4 विधा के लिए अंतक (cutoff) आवृत्ति \3 क्या है?",
        r"एकस्य वायु-पूर्णस्य आयताकार-तरङ्गपथकस्य परिमाणानि \1 तथा \2 सन्ति। \4 विधायै अन्तक-आवृत्तिः \3 का?",
    ),
    _r(
        rf"^A BJT operating in the active region has {_M} and base current {_M}\. Find the collector current {_M} and {_M}:$",
        r"सक्रिय क्षेत्र में कार्यरत BJT में \1 तथा आधार धारा \2 है। संग्राहक धारा \3 तथा \4 ज्ञात करें:",
        r"सक्रिय-क्षेत्रे कार्यरतस्य BJT मध्ये \1 आधार-धारा \2 च सन्ति। संग्राहक-धारां \3 तथा \4 अन्विष्यताम्:",
    ),
    _r(
        rf"^In the angular momentum eigenstate {_M}, what is the expectation value {_M} \(in units of {_M}\)\?$",
        r"कोणीय संवेग आइगेनअवस्था \1 में (\3 की इकाइयों में) प्रत्याशा मान \2 क्या है?",
        r"कोणीय-संवेग-आइगेन्-अवस्थायां \1 (\3 एककेषु) प्रत्याशा-मानं \2 किम्?",
    ),
    _r(
        rf"^Evaluate the positively oriented contour integral {_M} using Cauchy's residue theorem:$",
        r"कॉशी अवशेष प्रमेय द्वारा धनात्मक अभिविन्यासित समोच्च समाकलन \1 का मान ज्ञात करें:",
        r"कॉशी-अवशेष-प्रमेयेण धनात्मक-समोच्च-समाकलनं \1 गणयतु:",
    ),
    _r(
        rf"^In a Poisson process with mean {_M}, what is the probability of observing exactly {_M} events\?$",
        r"माध्य \1 वाली पॉसों प्रक्रिया में ठीक \2 घटनाएँ घटित होने की प्रायिकता क्या है?",
        r"माध्य-\1-युक्तायां पॉसों-प्रक्रियायां ठीकं \2 घटनानां प्रायिकता का?",
    ),
    _r(
        rf"^Using Cauchy's integral formula for derivatives, compute {_M}:$",
        r"अवकलजों के लिए कॉशी समाकलन सूत्र द्वारा \1 की गणना करें:",
        r"अवकलजेभ्यः कॉशी-समाकलन-सूत्रेण \1 गणयतु:",
    ),
    _r(
        rf"^When coupling angular momenta {_M} and {_M}, what is the total number of coupled basis states {_M} and range of {_M}\?$",
        r"कोणीय संवेग \1 एवं \2 के युग्मन पर युग्मित आधार अवस्थाओं की कुल संख्या \3 और \4 का परिसर क्या है?",
        r"कोणीय-संवेगयोः \1 तथा \2 युग्मने युग्मिताधार-अवस्थानां कुलसंख्या \3, \4 परिसरश्च कः?",
    ),
    _r(
        rf"^Compute the photon energy emitted when an electron in atomic hydrogen transitions from {_M} to {_M}:$",
        r"परमाण्वीय हाइड्रोजन में इलेक्ट्रॉन के \1 से \2 संक्रमण पर उत्सर्जित फोटॉन ऊर्जा ज्ञात करें:",
        r"परमाण्वीय-हाइड्रोजने इलेक्ट्रॉनस्य \1 तः \2 संक्रमणे उत्सर्जित-फोटॉन्-ऊर्जां गणयतु:",
    ),
    _r(
        rf"^A particle moves with speed {_M}\. What is its Lorentz factor {_M}\?$",
        r"एक कण वेग \1 से गति करता है। इसका लॉरेंत्ज़ कारक \2 क्या है?",
        r"एकः कणः वेगेन \1 चलति। अस्य लॉरेण्ट्ज़-कारकः \2 कः?",
    ),
    _r(
        rf"^At normal incidence from {_M} into {_M}, what percentage of incident EM power is transmitted\?$",
        r"\1 से \2 में अभिलंब आपतन पर आपतित विद्युतचुम्बकीय शक्ति का कितना प्रतिशत संचरित होता है?",
        r"\1 तः \2 मध्ये अभिलम्ब-आपतने आपतित-विद्युत्चुम्बकीय-शक्तेः कियत् प्रतिशतं संचर्यते?",
    ),
    _r(
        rf"^A ferromagnet above its Curie temperature obeys the Curie-Weiss law {_M} with {_M} and {_M}\. Find {_M} at {_M}:$",
        r"अपने क्यूरी ताप से ऊपर एक लौहचुम्बकीय पदार्थ \2 तथा \3 के साथ क्यूरी-वाइस नियम \1 का पालन करता है। \5 पर \4 ज्ञात करें:",
        r"स्व-क्यूरी-तापात् उपरि एकः लौहचुम्बकः \2 तथा \3 सह क्यूरी-वाइस-नियमं \1 पालयति। \5 काले \4 अन्विष्यताम्:",
    ),
    _r(
        rf"^A first-order RC filter has {_M} and {_M}\. What is its {_M} cutoff frequency {_M}\?$",
        r"एक प्रथम-कोटि RC फ़िल्टर में \1 और \2 हैं। इसकी \3 अंतक आवृत्ति \4 क्या है?",
        r"एकस्मिन् प्रथमकोटि-RC-छलन्यां \1 तथा \2 सन्ति। अस्याः \3 अन्तक-आवृत्तिः \4 का?",
    ),
    _r(
        rf"^An unpolarized light wave passes from medium {_M} to {_M}\. What is Brewster's angle {_M}\?$",
        r"एक अध्रुवित प्रकाश तरंग माध्यम \1 से \2 में जाती है। ब्रूस्टर कोण \3 क्या है?",
        r"एका अध्रुवित-प्रकाश-तरङ्गा माध्यमात् \1 तः \2 गच्छति। ब्रूस्टर्-कोणः \3 कः?",
    ),
    _r(
        rf"^An ideal inverting op-amp has {_M} and {_M}\. What is its closed-loop voltage gain {_M}\?$",
        r"एक आदर्श व्युत्क्रम (inverting) ऑप-ऐम्प में \1 एवं \2 हैं। इसका संवृत-पाश वोल्टता लाभ \3 क्या है?",
        r"एकस्मिन् आदर्श-व्युत्क्रम-ऑप-ऐम्पे \1 तथा \2 सन्ति। अस्य संवृत-पाश-वोल्टता-लाभः \3 कः?",
    ),
    _r(
        rf"^An ideal non-inverting op-amp has {_M} and {_M}\. What is its closed-loop voltage gain {_M}\?$",
        r"एक आदर्श अव्युत्क्रम (non-inverting) ऑप-ऐम्प में \1 एवं \2 हैं। इसका संवृत-पाश वोल्टता लाभ \3 क्या है?",
        r"एकस्मिन् आदर्श-अव्युत्क्रम-ऑप-ऐम्पे \1 तथा \2 सन्ति। अस्य संवृत-पाश-वोल्टता-लाभः \3 कः?",
    ),
    _r(
        rf"^In the normal Zeeman effect under a magnetic field {_M}, calculate the Larmor frequency shift {_M}:$",
        r"चुम्बकीय क्षेत्र \1 के अंतर्गत सामान्य ज़ीमान प्रभाव में लार्मर आवृत्ति विस्थापन \2 की गणना करें:",
        r"चुम्बकीय-क्षेत्रे \1 सामान्य-जीमान्-प्रभावे लार्मर-आवृत्ति-विस्थापनं \2 गणयतु:",
    ),
    _r(
        rf"^A n-type semiconductor has carrier concentration {_M}\. Calculate its Hall coefficient {_M} \(single-carrier model\):$",
        r"एक n-प्रकार के अर्धचालक की वाहक सांद्रता \1 है। एकल-वाहक मॉडल से इसका हॉल गुणांक \2 ज्ञात करें:",
        r"एकस्य n-प्रकार-अर्धचालकस्य वाहक-सांद्रता \1 अस्ति। अस्य हॉल-गुणकं \2 गणयतु:",
    ),
    _r(
        rf"^A p-type semiconductor has carrier concentration {_M}\. Calculate its Hall coefficient {_M} \(single-carrier model\):$",
        r"एक p-प्रकार के अर्धचालक की वाहक सांद्रता \1 है। एकल-वाहक मॉडल से इसका हॉल गुणांक \2 ज्ञात करें:",
        r"एकस्य p-प्रकार-अर्धचालकस्य वाहक-सांद्रता \1 अस्ति। अस्य हॉल-गुणकं \2 गणयतु:",
    ),
    _r(
        rf"^For the {_M} stationary eigenstate of a 1D quantum harmonic oscillator, what is the uncertainty product {_M} \(in units of {_M}\)\?$",
        r"1D क्वांटम आवर्ती दोलक की \1 स्थायी आइगेनअवस्था के लिए (\3 की इकाइयों में) अनिश्चितता गुणनफल \2 क्या है?",
        r"1D क्वाण्टम्-आवर्ती-दोलकस्य \1 स्थायि-आइगेन्-अवस्थायां (\3 एककेषु) अनिश्चितता-गुणनफलं \2 किम्?",
    ),
    _r(
        rf"^In the {_M} state of a 1D harmonic oscillator, the virial theorem gives the average potential energy {_M} \(in units of {_M}\) as:$",
        r"1D आवर्ती दोलक की \1 अवस्था में विरियल प्रमेय द्वारा औसत स्थितिज ऊर्जा \2 (\3 की इकाइयों में) कितनी होती है?",
        r"1D आवर्ती-दोलकस्य \1 अवस्थायां विरियल्-प्रमेयेण मध्यमा स्थितिज-ऊर्जा \2 (\3 एककेषु) का भवति?",
    ),
    _r(
        rf"^Compute the Bohr orbital radius {_M} for a hydrogenic ion with nuclear charge {_M} in shell {_M} \({ _M }\):$",
        r"नाभिकीय आवेश \2 और कोश \3 (\4) वाले हाइड्रोजन-सदृश आयन की बोर कक्षीय त्रिज्या \1 ज्ञात करें:",
        r"नाभिकीय-आवेशेन \2 कोशे \3 (\4) च युक्तस्य हाइड्रोजन-सदृश-आयनस्य बोर-त्रिज्यां \1 गणयतु:",
    ),
    _r(
        rf"^An ideal monatomic gas \({ _M }\) at {_M} expands adiabatically and reversibly to {_M} its initial volume\. What is the final temperature {_M}\?$",
        r"\2 पर एक आदर्श एकपरमाणुक गैस (\1) रुद्धोष्म एवं उत्क्रमणीय रूप से अपने प्रारंभिक आयतन के \3 तक फैलती है। अंतिम तापमान \4 क्या है?",
        r"\2 काले एका आदर्श-एकपरमाणुक-वायुः (\1) रुद्धोष्मम् उत्क्रमणीयं च स्व-आयतनस्य \3 यावत् प्रसरति। अन्तिमं तापमानं \4 किम्?",
    ),
    _r(
        rf"^An ideal diatomic gas \({ _M }\) at {_M} expands adiabatically and reversibly to {_M} its initial volume\. What is the final temperature {_M}\?$",
        r"\2 पर एक आदर्श द्विपरमाणुक गैस (\1) रुद्धोष्म एवं उत्क्रमणीय रूप से अपने प्रारंभिक आयतन के \3 तक फैलती है। अंतिम तापमान \4 क्या है?",
        r"\2 काले एका आदर्श-द्विपरमाणुक-वायुः (\1) रुद्धोष्मम् उत्क्रमणीयं च स्व-आयतनस्य \3 यावत् प्रसरति। अन्तिमं तापमानं \4 किम्?",
    ),
    _r(
        rf"^At room temperature \({ _M }\), compute the RMS Johnson-Nyquist thermal noise voltage across a {_M} resistor over bandwidth {_M}:$",
        r"कमरे के तापमान (\1) पर बैंडविड्थ \3 में \2 प्रतिरोधक के सिरों पर RMS जॉनसन-नाइक्विस्ट तापीय रव वोल्टता ज्ञात करें:",
        r"कक्ष-तापमाने (\1) विस्तारे \3, \2 प्रतिरोधके RMS जॉन्सन्-नाइक्विस्ट्-तापीय-रव-वोल्टतां गणयतु:",
    ),
    _r(
        rf"^According to the extreme single-particle nuclear shell model, what is the ground-state spin-parity {_M} of a nucleus with even {_M} and odd {_M} \({ _M }\)\?$",
        r"चरम एकल-कण नाभिकीय कोश मॉडल के अनुसार सम \2 तथा विषम \3 (\4) वाले नाभिक की आद्य-अवस्था प्रचक्रण-समता \1 क्या है?",
        r"एकल-कण-नाभिकीय-कोश-प्रतिरूपेण सम-\2-विषम-\3 (\4) नाभिकस्य आद्य-अवस्था-प्रचक्रण-समता \1 का?",
    ),
    _r(
        rf"^What is the degeneracy of the energy level {_M} of a 3D isotropic harmonic oscillator for a spin-(\d+)/(\d+) fermion \(including spin\)\?$",
        r"प्रचक्रण-\2/\3 फर्मिऑन (प्रचक्रण सहित) के लिए 3D समदैशिक आवर्ती दोलक के ऊर्जा स्तर \1 की अपभ्रष्टता क्या है?",
        r"प्रचक्रण-\2/\3-फर्मिऑन-कणाय (प्रचक्रणसहितं) 3D समदैशिक-आवर्ती-दोलकस्य ऊर्जा-स्तरस्य \1 अपभ्रष्टता का?",
    ),
    _r(
        rf"^What is the degeneracy of the energy level {_M} of a 3D isotropic harmonic oscillator for a spinless particle\?$",
        r"प्रचक्रणरहित कण के लिए 3D समदैशिक आवर्ती दोलक के ऊर्जा स्तर \1 की अपभ्रष्टता क्या है?",
        r"प्रचक्रण-रहित-कणाय 3D समदैशिक-आवर्ती-दोलकस्य ऊर्जा-स्तरस्य \1 अपभ्रष्टता का?",
    ),
    _r(
        rf"^Classify the following particle process under the Standard Model conservation laws: {_M}$",
        r"मानक मॉडल संरक्षण नियमों के अंतर्गत निम्नलिखित कण प्रक्रिया का वर्गीकरण करें: \1",
        r"मानक-प्रतिरूप-संरक्षण-नियमैः अधोलिखितां कण-प्रक्रियां वर्गीकरोतु: \1",
    ),
    # Remaining 65 single curated Physics concept questions
    _r(
        rf"^For any twice continuously differentiable vector field {_M}, the identity {_M} equals:$",
        r"किसी भी द्वि-सतत अवकलनीय सदिश क्षेत्र \1 के लिए सर्वसमिका \2 बराबर है:",
        r"कस्य अपि द्वि-सतत-अवकलनीय-सदिश-क्षेत्रस्य \1 कृते सर्वसमिका \2 समाना:",
    ),
    _r(
        rf"^For a scalar field {_M} of class {_M}, {_M} equals:$",
        r"वर्ग \2 के अदिश क्षेत्र \1 के लिए \3 बराबर है:",
        r"वर्ग-\2-अदिश-क्षेत्रस्य \1 कृते \3 समानम्:",
    ),
    _r(
        rf"^The Cauchy-Riemann equations in Cartesian coordinates for {_M} are:$",
        r"\1 के लिए कार्तीय निर्देशांकों में कॉशी-रीमान समीकरण हैं:",
        r"\1 कृते कार्तीय-निर्देशाङ्केषु कॉशी-रीमान्-समीकरणानि सन्ति:",
    ),
    _r(
        rf"^All eigenvalues of a Hermitian matrix {_M} are:$",
        r"किसी हर्मिटियन आव्यूह \1 के सभी आइगेनमान होते हैं:",
        r"हर्मिटियन्-आव्यूहस्य \1 सर्वाणि आइगेन्-मानानि भवन्ति:",
    ),
    _r(
        rf"^The Cayley-Hamilton theorem states that every square matrix {_M} satisfies:$",
        r"केली-हैमिल्टन प्रमेय कहता है कि प्रत्येक वर्ग आव्यूह \1 संतुष्ट करता है:",
        r"केली-हैमिल्टन्-प्रमेयः कथयति यत् प्रत्येकः वर्ग-आव्यूहः \1 सन्तृप्यति:",
    ),
    _r(
        rf"^The orthogonality relation for Legendre polynomials {_M} on {_M} is:$",
        r"\2 पर लेजेंड्रे बहुपदों \1 का लंबकोणीयता संबंध है:",
        r"\2 उपरि लेजेण्ड्रे-बहुपदानां \1 लम्बकोणीयता-सम्बन्धः अस्ति:",
    ),
    _r(
        rf"^The generating function for Hermite polynomials {_M} is:$",
        r"हर्मिट बहुपदों \1 का जनक फलन है:",
        r"हर्मिट्-बहुपदानां \1 जनक-फलनम् अस्ति:",
    ),
    _r(
        rf"^The Lie algebra commutation relation of the {_M} generators {_M} \(with {_M}\) is:$",
        r"\1 जनकों \2 (\3 के साथ) का ली-बीजगणित क्रमविनिमेय संबंध है:",
        r"\1 जनकानां \2 (\3 सह) ली-बीजगणित-क्रमविनिमेय-सम्बन्धः अस्ति:",
    ),
    _r(
        rf"^For a Poisson distribution with mean {_M}, the ratio of variance to mean is:$",
        r"माध्य \1 वाले पॉसों बंटन के लिए प्रसरण और माध्य का अनुपात है:",
        r"माध्य-\1-पॉसों-बण्टनाय प्रसरण-माध्ययोः अनुपातः अस्ति:",
    ),
    _r(
        rf"^By the convolution theorem, the Fourier transform of {_M} is proportional to:$",
        r"संवलन प्रमेय के अनुसार \1 का फूरियर रूपांतरण समानुपाती है:",
        r"संवलन-प्रमेयेण \1 इत्यस्य फूरियर-रूपान्तरणं समानुपाती अस्ति:",
    ),
    _r(
        r"^Match each orthogonal polynomial / function in List I with its generating weight function in List II:$",
        r"सूची I के प्रत्येक लंबकोणीय बहुपद / फलन का सूची II के उसके जनक भार फलन से मिलान करें:",
        r"सूच्याः I प्रत्येकं लम्बकोणीय-बहुपदं सूच्याः II जनक-भार-फलनेन सह मेलयतु:",
    ),
    _r(
        rf"^Assertion \(A\): The function {_M} is differentiable only at {_M} and nowhere analytic\. Reason \(R\): The Cauchy-Riemann equations for {_M} hold only at {_M}\.$",
        r"अभिकथन (A): फलन \1 केवल \2 पर अवकलनीय है और कहीं भी विश्लेषणात्मक नहीं है। कारण (R): \3 के कॉशी-रीमान समीकरण केवल \4 पर संतुष्ट होते हैं।",
        r"अभिकथनम् (A): फलनं \1 केवलं \2 उपरि अवकलनीयं न कुत्रापि विश्लेषणात्मकम्। कारणम् (R): \3 कॉशी-रीमान्-समीकरणानि केवलं \4 उपरि सत्यम्।",
    ),
    _r(
        rf"^A transformation {_M} is canonical if and only if the fundamental Poisson bracket satisfies:$",
        r"कोई रूपांतरण \1 विहित (canonical) है यदि और केवल यदि मूल पॉसों कोष्ठक संतुष्ट करे:",
        r"रूपान्तरणं \1 विहितम् अस्ति यदि केवलं यदि मूल-पॉसों-कोष्ठकः सन्तृप्यति:",
    ),
    _r(
        r"^By Bertrand's theorem, which central potentials yield closed bounded orbits for ALL bounded initial conditions\?$",
        r"बर्ट्रांड प्रमेय के अनुसार कौन-से केंद्रीय विभव सभी परिबद्ध प्रारंभिक अवस्थाओं के लिए बंद परिबद्ध कक्षाएँ देते हैं?",
        r"बर्ट्राण्ड्-प्रमेयेण के केन्द्रीय-विभवाः सर्वाभ्यः परिबद्ध-स्थितिभ्यः संवृत-कक्षाः ददति?",
    ),
    _r(
        rf"^In Hamilton-Jacobi theory, Hamilton's principal function {_M} satisfies:$",
        r"हैमिल्टन-जैकोबी सिद्धान्त में हैमिल्टन का मुख्य फलन \1 संतुष्ट करता है:",
        r"हैमिल्टन्-जैकोबी-सिद्धान्ते हैमिल्टनस्य मुख्य-फलनं \1 सन्तृप्यति:",
    ),
    _r(
        rf"^If the Lagrangian {_M} does not depend explicitly on a generalized coordinate {_M} \(cyclic coordinate\), then:$",
        r"यदि लैग्रांजियन \1 स्पष्ट रूप से व्यापक निर्देशांक \2 (चक्रीय निर्देशांक) पर निर्भर नहीं करता, तो:",
        r"यदि लैग्रांजियन् \1 स्पष्टतया व्यापक-निर्देशाङ्के \2 (चक्रीय-निर्देशाङ्के) न आश्रयते, तर्हि:",
    ),
    _r(
        rf"^Assertion \(A\): The rest mass of a composite bound nucleus is slightly less than the sum of its free nucleon masses\. Reason \(R\): Binding energy {_M} corresponds to negative potential energy, reducing the invariant mass by {_M}\.$",
        r"अभिकथन (A): संयुक्त बंधित नाभिक का विराम द्रव्यमान उसके मुक्त न्यूक्लियॉन द्रव्यमानों के योग से थोड़ा कम होता है। कारण (R): बंधन ऊर्जा \1 ऋणात्मक स्थितिज ऊर्जा से संबंधित है, जो अपरिवर्तित द्रव्यमान को \2 घटाती है।",
        r"अभिकथनम् (A): बद्ध-नाभिकस्य विराम-द्रव्यमानं मुक्त-न्यूक्लियॉन्-योगतः अल्पं न्यूनं भवति। कारणम् (R): बन्धन-ऊर्जा \1 ऋणात्मक-स्थितिज-ऊर्जया सह सम्बद्धा द्रव्यमानं \2 न्यूनीकरोति।",
    ),
    _r(
        rf"^For any planar rigid body lying in the {_M}-plane, the Perpendicular Axis Theorem states:$",
        r"\1-तल में स्थित किसी भी समतलीय दृढ़ पिण्ड के लिए लंबवत अक्ष प्रमेय कहता है:",
        r"\1-तले स्थितस्य समतलीय-दृढपिण्डस्य कृते लम्ब-अक्ष-प्रमेयः कथयति:",
    ),
    _r(
        rf"^The eigenfrequencies {_M} of a coupled linear mechanical system with kinetic matrix {_M} and potential matrix {_M} satisfy:$",
        r"गतिज आव्यूह \2 और स्थितिज आव्यूह \3 वाले युग्मित रैखिक यांत्रिक निकाय की आइगेन-आवृत्तियाँ \1 संतुष्ट करती हैं:",
        r"गतिज-आव्यूह-\2 तथा स्थितिज-आव्यूह-\3 युग्मित-यान्त्रिक-निकायस्य आइगेन्-आवृत्तयः \1 सन्तृप्यन्ति:",
    ),
    _r(
        rf"^Which spacetime quantity is Lorentz-invariant for a relativistic particle of energy {_M} and (\d+)-momentum {_M}\?$",
        r"ऊर्जा \1 और \2-संवेग \3 वाले आपेक्षिकीय कण के लिए कौन-सी दिक्-काल राशि लॉरेंत्ज़-अपरिवर्तित है?",
        r"ऊर्जा-\1 तथा \2-संवेग-\3 आपेक्षिकीय-कणस्य का दिक्काल-राशिः लॉरेण्ट्ज़-अपरिवर्तिता?",
    ),
    _r(
        r"^In differential form \(SI units\), Faraday's law of electromagnetic induction is:$",
        r"अवकल रूप (SI इकाइयों) में फैराडे का विद्युतचुम्बकीय प्रेरण नियम है:",
        r"अवकल-रूपे (SI एककेषु) फैराडे-विद्युत्चुम्बकीय-प्रेरण-नियमः अस्ति:",
    ),
    _r(
        rf"^At Brewster's angle {_M}, the reflected light from a dielectric interface is:$",
        r"ब्रूस्टर कोण \1 पर परावैद्युत अंतरापृष्ठ से परावर्तित प्रकाश होता है:",
        r"ब्रूस्टर्-कोणे \1 परावैद्युत-अन्तरापृष्ठात् परावर्तितः प्रकाशः भवति:",
    ),
    _r(
        rf"^According to the Larmor formula, the total power radiated by a non-relativistic point charge {_M} with acceleration {_M} is proportional to:$",
        r"लार्मर सूत्र के अनुसार त्वरण \2 वाले अनापेक्षिकीय बिन्दु आवेश \1 द्वारा विकिरित कुल शक्ति समानुपाती है:",
        r"लार्मर-सूत्रेण त्वरण-\2-युक्त-अनापेक्षिकीय-बिन्दु-आवेशेन \1 विकिरिता कुल-शक्तिः समानुपाती:",
    ),
    _r(
        rf"^In a hollow rectangular conducting waveguide of inner dimensions {_M}, the dominant \(lowest cutoff frequency\) mode is:$",
        r"आंतरिक आयाम \1 वाले खोखले आयताकार चालक तरंगपथक में प्रमुख (न्यूनतम अंतक आवृत्ति) विधा है:",
        r"आन्तरिक-परिमाण-\1-युक्ते आयताकार-चालक-तरङ्गपथके प्रमुखा (न्यूनतम-अन्तक-आवृत्तिः) विधा अस्ति:",
    ),
    _r(
        rf"^By the uniqueness theorem for electrostatics, the potential {_M} in a volume {_M} is uniquely determined if:$",
        r"स्थिरवैद्युतिकी के अद्वितीयता प्रमेय से आयतन \2 में विभव \1 अद्वितीय रूप से निर्धारित होता है यदि:",
        r"स्थिरवैद्युतिक्याः अद्वितीयता-प्रमेयेन आयतने \2 विभवः \1 अद्वितीयं निर्धार्यते यदि:",
    ),
    _r(
        rf"^The electromagnetic field strength tensor {_M} is:$",
        r"विद्युतचुम्बकीय क्षेत्र प्रबलता प्रदिश \1 होता है:",
        r"विद्युत्चुम्बकीय-क्षेत्र-प्रबलता-प्रदिशः \1 भवति:",
    ),
    _r(
        rf"^A static magnetic field {_M} does zero mechanical work on a moving point charge {_M} because:$",
        r"एक स्थिर चुम्बकीय क्षेत्र \1 गतिमान बिन्दु आवेश \2 पर शून्य यांत्रिक कार्य करता है क्योंकि:",
        r"एकं स्थिरं चुम्बकीय-क्षेत्रं \1 गतिशीले बिन्दु-आवेशे \2 शून्यं यान्त्रिकं कार्यं करोति यतः:",
    ),
    _r(
        rf"^The total wavefunction of two identical fermions \(half-integer spin\) under particle exchange {_M} must be:$",
        r"कण विनिमय \1 के अंतर्गत दो अभिन्न फर्मिऑन (अर्ध-पूर्णांक प्रचक्रण) का कुल तरंगफलन अवश्य होना चाहिए:",
        r"कण-विनिमये \1 द्वयोः अभिन्न-फर्मिऑनयोः कुल-तरङ्गफलनं भवितव्यम्:",
    ),
    _r(
        rf"^In non-degenerate time-independent perturbation theory, the second-order energy correction {_M} to the {_B} is:$",
        r"अ-अपभ्रष्ट समय-स्वतंत्र क्षोभ सिद्धान्त में \2 के लिए द्वितीय-कोटि ऊर्जा संशोधन \1 है:",
        r"अ-अपभ्रष्ट-काल-स्वतन्त्र-क्षोभ-सिद्धान्ते \2 कृते द्वितीय-कोटि-ऊर्जा-संशोधनं \1 अस्ति:",
    ),
    _r(
        rf"^The minimum dimensionality of the Dirac matrices {_M} satisfying the Clifford algebra in {_M} spacetime dimensions is:$",
        r"\2 दिक्-काल आयामों में क्लिफ़ोर्ड बीजगणित संतुष्ट करने वाले डिराक आव्यूहों \1 का न्यूनतम आयाम है:",
        r"\2 दिक्काल-आयामेषु क्लिफोर्ड्-बीजगणितं सन्तृप्यतः डिराक-आव्यूहानां \1 न्यूनतमः आयामः अस्ति:",
    ),
    _r(
        rf"^By the Optical Theorem, the total scattering cross-section {_M} is related to the forward scattering amplitude {_M} by:$",
        r"प्रकाशीय प्रमेय के अनुसार कुल प्रकीर्णन अनुप्रस्थ-काट \1 अग्र प्रकीर्णन आयाम \2 से संबंधित है:",
        r"प्रकाशीय-प्रमेयेन कुल-प्रकीर्णन-क्षेत्रं \1 अग्र-प्रकीर्णन-आयामेन \2 सम्बद्धम्:",
    ),
    _r(
        rf"^The Pauli matrices satisfy {_M}:$",
        r"पाउली आव्यूह \1 संतुष्ट करते हैं:",
        r"पाउली-आव्यूहाः \1 सन्तृप्यन्ति:",
    ),
    _r(
        rf"^Fermi's Golden Rule states that the transition rate {_M} under a constant perturbation {_M} into a continuum of density {_M} is:$",
        r"फर्मी के स्वर्णिम नियम के अनुसार घनत्व \3 के सांतत्यक में नियत क्षोभ \2 के तहत संक्रमण दर \1 है:",
        r"फर्मी-स्वर्ण-नियमेन घनत्वस्य \3 सातत्यके नियत-क्षोभेण \2 संक्रमण-दरः \1 अस्ति:",
    ),
    _r(
        rf"^The generalized Robertson-Schrödinger uncertainty relation for Hermitian operators {_M} and {_M} gives:$",
        r"हर्मिटियन संकारकों \1 और \2 के लिए व्यापक रॉबर्टसन-श्रोडिंगर अनिश्चितता संबंध देता है:",
        r"हर्मिटियन्-संकारकाभ्यां \1 तथा \2 व्यापक-रॉबर्टसन्-श्रोडिंगर्-अनिश्चितता-सम्बन्धः ददाति:",
    ),
    _r(
        rf"^For ANY normalized trial wavefunction {_M}, the Rayleigh-Ritz variational expectation value satisfies:$",
        r"किसी भी प्रसामान्यीकृत परीक्षण तरंगफलन \1 के लिए रेले-रिट्ज़ विचरण प्रत्याशा मान संतुष्ट करता है:",
        r"कस्य अपि प्रसामान्यीकृत-परीक्षण-तरङ्गफलनस्य \1 कृते रेले-रिट्ज़-विचरण-मानं सन्तृप्यति:",
    ),
    _r(
        rf"^From the Helmholtz free energy differential {_M}, the corresponding Maxwell relation is:$",
        r"हेल्महोल्ट्ज़ मुक्त ऊर्जा अवकल \1 से संगत मैक्सवेल संबंध है:",
        r"हेल्महोल्ट्ज़-मुक्त-ऊर्जा-अवकलात् \1 संगतः मैक्सवेल-सम्बन्धः अस्ति:",
    ),
    _r(
        rf"^For a 3D ideal relativistic boson gas \(photon gas\) obeying {_M}, the radiation energy density {_M} scales with temperature as:$",
        r"\1 का पालन करने वाली 3D आदर्श आपेक्षिकीय बोसॉन गैस (फोटॉन गैस) हेतु विकिरण ऊर्जा घनत्व \2 तापमान पर निर्भर करता है:",
        r"\1 पालयन्त्याः 3D आदर्श-आपेक्षिकीय-बोसॉन्-वायोः विकिरण-ऊर्जा-घनत्वं \2 तापमानम् अनुसरति:",
    ),
    _r(
        rf"^For a non-relativistic 3D ideal Bose gas \({ _M }\), the condensate fraction {_M} below {_M} varies as:$",
        r"अनापेक्षिकीय 3D आदर्श बोस गैस (\1) के लिए \3 से नीचे संघनित अंश \2 बदलता है:",
        r"अनापेक्षिकीय-3D-आदर्श-बोस-वायवे (\1) \3 अधः संघनित-अंशः \2 परिवर्तते:",
    ),
    _r(
        rf"^Does the 1D Ising model with short-range nearest-neighbor coupling {_M} exhibit a spontaneous ferromagnetic phase transition at any finite {_M}\?$",
        r"क्या लघु-परास निकटतम-पड़ोसी युग्मन \1 वाला 1D आइजिंग मॉडल किसी परिमित \2 पर स्वतः लौहचुम्बकीय प्रावस्था संक्रमण दर्शाता है?",
        r"किं लघु-परास-युग्मन-\1-युक्तम् 1D आइजिङ्ग्-प्रतिरूपं कस्मिन् अपि परिमिते \2 स्वतः लौहचुम्बकीय-प्रावस्था-संक्रमणं दर्शयति?",
    ),
    _r(
        rf"^For a 3D non-relativistic ideal Fermi gas at {_M}, the average energy per particle {_M} in terms of the Fermi energy {_M} is:$",
        r"\1 पर 3D अनापेक्षिकीय आदर्श फर्मी गैस में फर्मी ऊर्जा \3 के पदों में प्रति कण औसत ऊर्जा \2 है:",
        r"\1 काले 3D अनापेक्षिकीय-आदर्श-फर्मी-वायौ फर्मी-ऊर्जा-\3-पदेषु प्रति-कण-मध्यम-ऊर्जा \2 अस्ति:",
    ),
    _r(
        rf"^In the canonical ensemble with partition function {_M}, the Helmholtz free energy {_M} equals:$",
        r"विभाजन फलन \1 वाले विहित समुच्चय में हेल्महोल्ट्ज़ मुक्त ऊर्जा \2 बराबर है:",
        r"विभाजन-फलन-\1-युक्ते विहित-समुच्चये हेल्महोल्ट्ज़-मुक्त-ऊर्जा \2 समाना:",
    ),
    _r(
        rf"^De Morgan's theorem states that {_M} is logically equivalent to:$",
        r"डी मॉर्गन प्रमेय कहता है कि \1 तार्किक रूप से समतुल्य है:",
        r"डी-मॉर्गन्-प्रमेयः कथयति यत् \1 तार्किकतया समतुल्यम्:",
    ),
    _r(
        r"^A lock-in amplifier extracts weak periodic signals buried in broadband noise using:$",
        r"एक लॉक-इन प्रवर्धक ब्रॉडबैंड रव में दबे दुर्बल आवर्ती संकेतों को किसके उपयोग से निकालता है?",
        r"एकः लॉक्-इन्-प्रवर्धकः विस्तृत-रवे निमग्नान् दुर्बल-आवर्ती-संकेतान् केन निष्कासयति?",
    ),
    _r(
        rf"^In the (\d+) microprocessor, the Program Counter \(PC\) and Stack Pointer \(SP\) are each:$",
        r"\1 माइक्रोप्रोसेसर में प्रोग्राम काउंटर (PC) और स्टैक पॉइंटर (SP) प्रत्येक होते हैं:",
        r"\1 सूक्ष्मप्रक्रमके प्रोग्राम्-काउण्टरः (PC) स्टैक्-पॉइण्टरः (SP) च प्रत्येकं भवतः:",
    ),
    _r(
        rf"^For an ideal inverting operational amplifier with input resistor {_M} and feedback resistor {_M}, the closed-loop voltage gain is:$",
        r"निवेश प्रतिरोधक \1 और पुनर्भरण प्रतिरोधक \2 वाले आदर्श व्युत्क्रम ऑप-ऐम्प का संवृत-पाश वोल्टता लाभ है:",
        r"निवेश-प्रतिरोधक-\1 तथा पुनर्भरण-प्रतिरोधक-\2 आदर्श-व्युत्क्रम-ऑप-ऐम्पस्य वोल्टता-लाभः अस्ति:",
    ),
    _r(
        r"^The characteristic equation of a JK flip-flop is:$",
        r"JK फ्लिप-फ्लॉप का अभिलाक्षणिक समीकरण है:",
        r"JK फ्लिप्-फ्लॉपस्य अभिलाक्षणिक-समीकरणम् अस्ति:",
    ),
    _r(
        r"^For an ideal op-amp, the Common-Mode Rejection Ratio \(CMRR\) and input impedance are respectively:$",
        r"एक आदर्श ऑप-ऐम्प के लिए कॉमन-मोड रिजेक्शन रेशियो (CMRR) और निवेश प्रतिबाधा क्रमशः हैं:",
        r"आदर्श-ऑप-ऐम्पस्य कृते CMRR तथा निवेश-प्रतिबाधा क्रमशः स्तः:",
    ),
    _r(
        rf"^Hund's rule predicts that for a less-than-half-filled subshell, the ground-state spectroscopic term {_M} has:$",
        r"हुंड नियम के अनुसार आधे से कम भरे उपकोश के लिए आद्य-अवस्था स्पेक्ट्रमी पद \1 में होता है:",
        r"हुण्ड्-नियमेन अर्धात् न्यून-पूर्ण-उपकोशाय आद्य-अवस्था-वर्णपट-पदे \1 भवति:",
    ),
    _r(
        r"^The electric dipole selection rules for pure rotational transitions in a rigid diatomic molecule are:$",
        r"दृढ़ द्विपरमाणुक अणु में शुद्ध घूर्णी संक्रमणों के लिए विद्युत द्विध्रुव चयन नियम हैं:",
        r"दृढ-द्विपरमाणुक-अणौ शुद्ध-घूर्णन-संक्रमणाय विद्युत्-द्विध्रुव-चयन-नियमाः सन्ति:",
    ),
    _r(
        r"^The selection rule for pure rotational Raman scattering in a linear molecule is:$",
        r"रैखिक अणु में शुद्ध घूर्णी रमन प्रकीर्णन का चयन नियम है:",
        r"रैखिक-अणौ शुद्ध-घूर्णन-रमन्-प्रकीर्णनस्य चयन-नियमः अस्ति:",
    ),
    _r(
        rf"^The ratio of Einstein's spontaneous emission coefficient {_M} to stimulated emission coefficient {_M} at frequency {_M} scales as:$",
        r"आवृत्ति \3 पर आइंस्टीन के स्वतः उत्सर्जन गुणांक \1 और उद्दीपित उत्सर्जन गुणांक \2 का अनुपात समानुपाती है:",
        r"आवृत्तौ \3 आइंस्टीनस्य स्वतः-उत्सर्जन-गुणकस्य \1 उद्दीपित-गुणकस्य \2 च अनुपातः समानुपाती:",
    ),
    _r(
        rf"^According to Moseley's law for {_M} X-ray lines, the square root of emitted frequency {_M} varies linearly with:$",
        r"\1 X-किरण रेखाओं हेतु मोज़ले नियम के अनुसार उत्सर्जित आवृत्ति का वर्गमूल \2 किसके साथ रैखिक रूप से बदलता है?",
        r"\1 X-किरण-रेखाभ्यः मोज़ले-नियमेन उत्सर्जित-आवृत्तेः वर्गमूलं \2 केन रैखिकं परिवर्तते?",
    ),
    _r(
        rf"^The Landé {_M}-factor for a pure spin state \({ _M }\) is:$",
        r"शुद्ध प्रचक्रण अवस्था (\2) के लिए लांडे \1-गुणांक है:",
        r"शुद्ध-प्रचक्रण-अवस्थायाः (\2) कृते लाण्डे-\1-गुणकः अस्ति:",
    ),
    _r(
        r"^The atomic packing factor \(APF\) of a Face-Centered Cubic \(FCC\) lattice of identical hard spheres is:$",
        r"समान कठोर गोलों के फलक-केंद्रित घनीय (FCC) जालक का परमाण्वीय संकुलन गुणांक (APF) है:",
        r"समान-कठोर-गोलकानां फलक-केन्द्रित-घनीय-(FCC)-जालकस्य परमाण्वीय-संकुलन-गुणकः (APF) अस्ति:",
    ),
    _r(
        rf"^For a Body-Centered Cubic \(BCC\) Bravais lattice, X-ray diffraction reflections {_M} are allowed only when:$",
        r"काय-केंद्रित घनीय (BCC) ब्रेवे जालक के लिए X-किरण विवर्तन परावर्तन \1 केवल तभी अनुमत हैं जब:",
        r"काय-केन्द्रित-घनीय-(BCC)-जालकस्य X-किरण-विवर्तन-परावर्तनानि \1 केवलं तदा अनुमतानि यदा:",
    ),
    _r(
        rf"^At very low temperatures \({ _M }\), the lattice heat capacity of a 3D crystalline insulator obeys the Debye law:$",
        r"अति निम्न तापमान (\1) पर 3D क्रिस्टलीय कुचालक की जालक ऊष्मा धारिता डिबाई नियम का पालन करती है:",
        r"अति-न्यून-तापमाने (\1) 3D स्फटिक-कुचालकस्य जालक-ऊष्मा-धारिता डिबाई-नियमं पालयति:",
    ),
    _r(
        rf"^The Meissner effect proves that a superconductor below {_M} is not merely a perfect conductor, because it:$",
        r"माइसनर प्रभाव सिद्ध करता है कि \1 से नीचे अतिचालक केवल आदर्श चालक नहीं है, क्योंकि वह:",
        r"माइस्नर्-प्रभावः साधयति यत् \1 अधः अतिचालकः केवलम् आदर्श-चालकः नास्ति, यतः सः:",
    ),
    _r(
        rf"^The superconducting magnetic flux quantum {_M} in the BCS/Josephson framework is:$",
        r"BCS/जोसेफसन ढाँचे में अतिचालक चुम्बकीय फ्लक्स क्वांटम \1 है:",
        r"BCS/जोसेफसन्-पद्धतौ अतिचालक-चुम्बकीय-फ्लक्स्-क्वाण्टम् \1 अस्ति:",
    ),
    _r(
        rf"^In the effective mass tensor formula {_M}, at the top of a valence band where curvature is negative, the effective mass of an electron is:$",
        r"प्रभावी द्रव्यमान प्रदिश सूत्र \1 में संयोजकता बैंड के शीर्ष पर जहाँ वक्रता ऋणात्मक है, इलेक्ट्रॉन का प्रभावी द्रव्यमान होता है:",
        r"प्रभावी-द्रव्यमान-सूत्रे \1 संयोजकता-बैंडस्य शीर्षे यत्र वक्रता ऋणात्मिका, इलेक्ट्रॉनस्य प्रभावी-द्रव्यमानं भवति:",
    ),
    _r(
        r"^The Geiger-Nuttall law explains the huge span of alpha-decay half-lives through:$",
        r"गाइगर-नटल नियम अल्फा-क्षय अर्ध-आयु के विशाल विस्तार की व्याख्या किसके माध्यम से करता है?",
        r"गाइगर्-नटल्-नियमः अल्फा-क्षय-अर्धायुषः विशाल-विस्तारं केन व्याख्याति?",
    ),
    _r(
        r"^Parity violation in the weak interaction was famously demonstrated by C\. S\. Wu's experiment on polarized:$",
        r"दुर्बल अन्योन्यक्रिया में समता उल्लंघन को सी. एस. वू के प्रयोग ने किस ध्रुवित नाभिक पर सिद्ध किया था?",
        r"दुर्बल-अन्योन्यक्रियायां समता-उल्लंघनं C. S. Wu प्रयोगेण कस्मिन् ध्रुवित-नाभिके सिद्धम्?",
    ),
    _r(
        rf"^Strangeness \({ _M }\) is conserved in which fundamental interactions\?$",
        r"विचित्रता (\1) किन मूल अन्योन्यक्रियाओं में संरक्षित रहती है?",
        r"विचित्रता (\1) कासु मूल-अन्योन्यक्रियासु संरक्षिता भवति?",
    ),
    _r(
        rf"^The Gell-Mann–Nishijima formula relates electric charge {_M}, third component of isospin {_M}, baryon number {_M}, and strangeness {_M} as:$",
        r"गेल-मान–निशिजिमा सूत्र विद्युत आवेश \1, आइसोस्पिन के तीसरे घटक \2, बेरिऑन संख्या \3 और विचित्रता \4 को जोड़ता है:",
        r"गेल्-मान्–निशिजिमा-सूत्रं विद्युत्-आवेशं \1, आइसोस्पिन्-तृतीय-घटकं \2, बेरिऑन्-संख्यां \3, विचित्रतां \4 च योजयति:",
    ),
    _r(
        r"^The universally established nuclear magic numbers corresponding to closed proton or neutron shells are:$",
        r"संवृत प्रोटॉन या न्यूट्रॉन कोशों के संगत सार्वभौमिक नाभिकीय जादुई संख्याएँ हैं:",
        r"संवृत-प्रोटॉन्-न्यूट्रॉन्-कोशानाम् अनुरूपं सार्वभौमिक-नाभिकीय-माया-संख्याः सन्ति:",
    ),
    _r(
        rf"^The quark composition of a proton \({ _M }\) and a neutron \({ _M }\) are respectively:$",
        r"प्रोटॉन (\1) और न्यूट्रॉन (\2) का क्वार्क संघटन क्रमशः है:",
        r"प्रोटॉनस्य (\1) न्यूट्रॉनस्य (\2) च क्वार्क-संघटनं क्रमशः अस्ति:",
    ),
]

# ---------------------------------------------------------------------------
# 3. BOTANY STEM TEMPLATES (parametric + top combinatorial templates)
# ---------------------------------------------------------------------------
BOTANY_STEM_RULES: List[TemplateRule] = [
    _r(
        rf"^An enzyme follows Michaelis-Menten kinetics with {_M} and {_M}\. Calculate the initial velocity {_M} at substrate concentration {_M}:$",
        r"एक एन्ज़ाइम \1 और \2 के साथ माइकेलिस-मेंटेन बलगतिकी का पालन करता है। क्रियाधार सांद्रता \4 पर प्रारंभिक वेग \3 की गणना करें:",
        r"एकः एन्जाइमः \1 तथा \2 सह माइकेलिस्-मेण्टेन्-बलगतिकीं पालयति। क्रियाधार-सांद्रतायां \4 प्रारम्भिक-वेगं \3 गणयतु:",
    ),
    _r(
        rf"^Which single combined statement is ENTIRELY accurate for {_B}, {_B} embryo sac, and {_B}\?$",
        r"\1, \2 भ्रूणकोश तथा \3 के लिए कौन-सा एक संयुक्त कथन पूर्णतः सत्य है?",
        r"\1, \2 भ्रूणकोशः, तथा \3 कृते कतमम् एकं संयुक्तं कथनं पूर्णतः सत्यम् अस्ति?",
    ),
    _r(
        rf"^A plant cell has solute potential {_M} and pressure \(turgor\) potential {_M} \(negligible {_M}\)\. Calculate {_M}:$",
        r"एक पादप कोशिका का विलेय विभव \1 और दाब (स्फीति) विभव \2 (नगण्य \3) है। \4 की गणना करें:",
        r"एकायाः पादप-कोशिकायाः विलेय-विभवः \1 दाब-विभवः \2 (नगण्यम् \3) च स्तः। \4 गणयतु:",
    ),
    _r(
        rf"^Match the defining feature pair for {_B} vs {_B}:$",
        r"\1 बनाम \2 के लिए परिभाषित लक्षण युग्म का मिलान करें:",
        r"\1 बनाम \2 कृते परिभाषा-लक्षण-युग्मं मेलयतु:",
    ),
    _r(
        rf"^In a (\d+)-point linkage test cross, recombination distances are {_M}, {_M}, and {_M} \(neglecting double crossovers\)\. What is the gene order and total span\?$",
        r"एक \1-बिन्दु सहलग्नता परीक्षण संकरण में पुनर्योजन दूरियाँ \2, \3 और \4 हैं (द्वि-विनिमय उपेक्षणीय)। जीन क्रम एवं कुल विस्तार क्या है?",
        r"एकस्मिन् \1-बिन्दु-सहलग्नता-परीक्षण-संकरणे पुनर्योजन-दूरत्वानि \2, \3, \4 च सन्ति। जीन-क्रमः कुल-विस्तारश्च कः?",
    ),
    _r(
        rf"^Select the verified match for economic crops {_B} and {_B}:$",
        r"आर्थिक फसलों \1 तथा \2 के लिए सत्यापित मिलान चुनें:",
        r"आर्थिक-शस्ययोः \1 तथा \2 कृते सत्यापितं मेलनं चिनोतु:",
    ),
    _r(
        rf"^Pair the verified biotechnology roles of {_B} and {_B}:$",
        r"जैवप्रौद्योगिकी में \1 तथा \2 की सत्यापित भूमिकाओं का मिलान करें:",
        r"जैवप्रौद्योगिक्यां \1 तथा \2 अनयोः सत्यापित-भूमिकानां मेलनं करोतु:",
    ),
    _r(
        rf"^Pair the verified biotechnology roles of {_B} and {_I}:$",
        r"जैवप्रौद्योगिकी में \1 तथा \2 की सत्यापित भूमिकाओं का मिलान करें:",
        r"जैवप्रौद्योगिक्यां \1 तथा \2 अनयोः सत्यापित-भूमिकानां मेलनं करोतु:",
    ),
    _r(
        rf"^Pair the verified biotechnology roles of {_I} and {_B}:$",
        r"जैवप्रौद्योगिकी में \1 तथा \2 की सत्यापित भूमिकाओं का मिलान करें:",
        r"जैवप्रौद्योगिक्यां \1 तथा \2 अनयोः सत्यापित-भूमिकानां मेलनं करोतु:",
    ),
    _r(
        rf"^Compare {_B} and {_B} accurately:$",
        r"\1 तथा \2 की सटीक तुलना करें:",
        r"\1 तथा \2 अनयोः सम्यक् तुलनां करोतु:",
    ),
    _r(
        rf"^Match {_B} and {_B} to their causal agents:$",
        r"\1 एवं \2 का उनके रोगकारकों से मिलान करें:",
        r"\1 तथा \2 अनयोः तेषां रोगकारकैः सह मेलनं करोतु:",
    ),
    _r(
        rf"^An ecosystem reports Net Primary Productivity {_M} and autotrophic respiration {_M}\. Find Gross Primary Productivity \(GPP\):$",
        r"एक पारितंत्र की निवल प्राथमिक उत्पादकता \1 और स्वपोषी श्वसन \2 है। सकल प्राथमिक उत्पादकता (GPP) ज्ञात करें:",
        r"एकस्य पारितन्त्रस्य निवल-प्राथमिक-उत्पादकता \1 स्वपोषी-श्वसनं \2 च सन्ति। सकल-प्राथमिक-उत्पादकतां (GPP) गणयतु:",
    ),
    _r(
        rf"^Evaluate the plant pathology pair: {_B} and {_B} \({ _I }\):$",
        r"पादप रोगविज्ञान युग्म का मूल्यांकन करें: \1 तथा \2 (\3):",
        r"पादप-रोगविज्ञान-युग्मं परीक्षताम्: \1 तथा \2 (\3):",
    ),
    _r(
        rf"^A double-stranded plant genomic DNA fragment of {_M} bp contains {_M} adenine \(A\)\. How many guanine \(G\) nucleotides are present across both strands \(total {_M} nt\)\?$",
        r"\1 क्षारक युग्म (bp) के द्विसूत्री पादप जीनोमिक DNA खंड में \2 एडेनिन (A) है। दोनों रज्जुकों (कुल \3 nt) में कितने ग्वानिन (G) न्यूक्लियोटाइड हैं?",
        r"\1 bp युक्तस्य द्विसूत्री-पादप-DNA-खण्डे \2 एडेनिन् (A) अस्ति। उभयोः रज्ज्वोः (कुलं \3 nt) कति ग्वानिन् (G) न्यूक्लियोटाइडाः सन्ति?",
    ),
    _r(
        rf"^In a dihybrid test cross of {_M} progeny, {_M} individuals exhibit recombinant phenotypes\. What is the genetic map distance between the two linked loci\?$",
        r"\1 संततियों के द्विसंकर परीक्षण संकरण में \2 व्यक्ति पुनर्योजित लक्षणप्ररूप दर्शाते हैं। दोनों सहलग्न स्थलों के बीच आनुवंशिक मानचित्र दूरी क्या है?",
        r"\1 सन्ततीनां द्विसंकर-परीक्षण-संकरणे \2 जीवाः पुनर्योजित-लक्षणप्ररूपं दर्शयन्ति। द्वयोः सहलग्न-स्थलयोः मध्ये आनुवंशिक-मानचित्र-दूरत्वं किम्?",
    ),
    _r(
        rf"^Pair the embryological type {_B} with the stem anatomy of {_B}:$",
        r"भ्रूणविज्ञान प्रकार \1 का \2 की तना शारीरिकी के साथ मिलान करें:",
        r"भ्रूणविज्ञान-प्रकारं \1, \2 इत्यस्य काण्ड-शारीरिक्या सह मेलयतु:",
    ),
    _r(
        rf"^A plant population grows logistically with intrinsic rate {_M}, carrying capacity {_M}, and current size {_M}\. Compute {_M}:$",
        r"एक पादप समष्टि आंतरिक वृद्धि दर \1, धारण क्षमता \2 और वर्तमान आकार \3 के साथ लॉजिस्टिक रूप से बढ़ती है। \4 की गणना करें:",
        r"एका पादप-समष्टिः आन्तरिक-वेगेन \1, धारण-क्षमतया \2, वर्तमान-आकारेण \3 च लॉजिस्टिक-रीत्या वर्धते। \4 गणयतु:",
    ),
    _r(
        rf"^When distinguishing {_B} \({ _I }\) from {_B} \({ _I }\) in a taxonomic key, which feature pair correctly separates {_B} vs {_B}\?$",
        r"वर्गिकी कुंजी में \1 (\2) को \3 (\4) से अलग करते समय कौन-सा लक्षण युग्म \5 बनाम \6 को सही रूप से पृथक करता है?",
        r"वर्गिकी-कुञ्ज्याम् \1 (\2) तथा \3 (\4) पृथक्करणे किं लक्षण-युग्मं \5 बनाम \6 सम्यक् विभजति?",
    ),
    _r(
        rf"^An enzyme \({ _M }\) encounters a pure competitive inhibitor at {_M} with {_M}\. Calculate the apparent {_M}:$",
        r"एक एन्ज़ाइम (\1) को \3 के साथ \2 पर शुद्ध प्रतिस्पर्धी संदमक मिलता है। आभासी \4 की गणना करें:",
        r"एकः एन्जाइमः (\1) \3 सह \2 उपरि शुद्ध-प्रतिस्पर्धी-संदमकं प्राप्नोति। आभासी \4 गणयतु:",
    ),
    _r(
        rf"^Evaluate the taxonomy pair — {_B} and {_B}:$",
        r"वर्गिकी युग्म का मूल्यांकन करें — \1 एवं \2:",
        r"वर्गिकी-युग्मं परीक्षताम् — \1 तथा \2:",
    ),
    _r(
        rf"^Match the signaling antagonism/pair of {_B} vs {_B}:$",
        r"\1 बनाम \2 के संकेतन युग्म/विरोध का मिलान करें:",
        r"\1 बनाम \2 अनयोः संकेत-युग्मं मेलयतु:",
    ),
    _r(
        rf"^The genus {_I} belongs to which flowering plant family\?$",
        r"वंश \1 किस पुष्पीय पादप कुल से संबंधित है?",
        r"वंशः \1 कस्मिन् पुष्प-पादप-कुले अन्तर्भवति?",
    ),
    _r(
        rf"^To assimilate {_M} molecule\(s\) of {_M} via the {_B} pathway \(ignoring photorespiration\), how many ATP and NADPH molecules are consumed\?$",
        r"प्रकाशश्वसन को नगण्य मानते हुए \3 पथ द्वारा \2 के \1 अणु के स्वांगीकरण हेतु कितने ATP और NADPH अणु व्यय होते हैं?",
        r"प्रकाशश्वसनं त्यक्त्वा \3 मार्गेण \2 इत्यस्य \1 अणोः स्वाङ्गीकरणाय कति ATP तथा NADPH अणवः व्यय्यन्ते?",
    ),
    _r(
        rf"^In a Hardy-Weinberg plant population of {_M} individuals with recessive allele frequency {_M}, how many individuals are expected to show the {_B} \({ _M }\) and be {_B} \({ _M }\)\?$",
        r"\1 पादपों की हार्डी-वाइनबर्ग समष्टि में अप्रभावी युग्मविकल्पी आवृत्ति \2 होने पर कितने पादप \3 (\4) तथा कितने \5 (\6) होंगे?",
        r"\1 पादपानां हार्डी-वाइनबर्ग-समष्टौ अप्रभावि-आवृत्तौ \2, कति पादपाः \3 (\4) तथा कति \5 (\6) भविष्यन्ति?",
    ),
    _r(
        rf"^In a large random-mating plant population in Hardy-Weinberg equilibrium, the frequency of the recessive allele is {_M}\. What is the frequency of heterozygous carriers \({ _M }\)\?$",
        r"हार्डी-वाइनबर्ग संतुलन में बड़ी यादृच्छिक-संयोजन पादप समष्टि में अप्रभावी युग्मविकल्पी की आवृत्ति \1 है। विषमयुग्मजी वाहकों (\2) की आवृत्ति क्या है?",
        r"हार्डी-वाइनबर्ग-संतुलने यादृच्छिक-संयोजन-समष्टौ अप्रभावि-युग्मविकल्पिनः आवृत्तिः \1 अस्ति। विषमयुग्मजी-वाहकानाम् (\2) आवृत्तिः का?",
    ),
    _r(
        rf"^In a dihybrid cross showing {_B}, what are the expected F2 phenotypic counts out of {_M} progeny\?$",
        r"\1 दर्शाने वाले द्विसंकर संकरण में \2 संततियों में से अपेक्षित F2 लक्षणप्ररूप संख्याएँ क्या हैं?",
        r"\1 प्रदर्शयति द्विसंकर-संकरणे \2 सन्ततिषु अपेक्षिताः F2 लक्षणप्ररूप-संख्याः काः?",
    ),
    _r(
        rf"^In a (\d+)-point test cross, {_M} double crossovers were expected but only {_M} were observed\. Calculate the coefficient of coincidence \(CoC\) and interference \({ _M }\):$",
        r"एक \1-बिन्दु परीक्षण संकरण में \2 द्वि-विनिमय अपेक्षित थे परन्तु केवल \3 प्रेक्षित हुए। संपात गुणांक (CoC) एवं व्यतिकरण (\4) की गणना करें:",
        r"एकस्मिन् \1-बिन्दु-परीक्षण-संकरणे \2 द्वि-विनिमयाः अपेक्षिताः किन्तु केवलं \3 दृष्टाः। संपात-गुणकं (CoC) व्यतिकरणं (\4) च गणयतु:",
    ),
    _r(
        rf"^Using the van 't Hoff equation {_M} \({ _M }\), find {_M} of a {_M} ideal NaCl solution \({ _M }\) at {_M}:$",
        r"वान्ट हॉफ समीकरण \1 (\2) का उपयोग कर \6 पर \4 आदर्श NaCl विलयन (\5) का \3 ज्ञात करें:",
        r"वाण्ट्-हॉफ्-समीकरणेन \1 (\2), \6 काले \4 आदर्श-NaCl-विलयनस्य (\5) \3 गणयतु:",
    ),
    _r(
        rf"^Using the van 't Hoff equation {_M} \({ _M }\), find {_M} of a {_M} ideal CaCl\$_2\$ solution \({ _M }\) at {_M}:$",
        r"वान्ट हॉफ समीकरण \1 (\2) का उपयोग कर \6 पर \4 आदर्श CaCl$_2$ विलयन (\5) का \3 ज्ञात करें:",
        r"वाण्ट्-हॉफ्-समीकरणेन \1 (\2), \6 काले \4 आदर्श-CaCl$_2$-विलयनस्य (\5) \3 गणयतु:",
    ),
    _r(
        rf"^Compare phloem mobility and classic deficiency symptom of {_B} vs {_B}:$",
        r"\1 बनाम \2 की फ्लोएम गतिशीलता और प्रमुख हीनता लक्षण की तुलना करें:",
        r"\1 बनाम \2 अनयोः फ्लोएम्-गतिशीलतायाः न्यूनता-लक्षणस्य च तुलनां करोतु:",
    ),
    _r(
        rf"^If producers \(T1\) fix {_M} of net primary energy, how much energy reaches the {_B} under Lindeman's (\d+)% law\?$",
        r"यदि उत्पादक (T1) \1 निवल प्राथमिक ऊर्जा स्थिर करते हैं, तो लिंडमैन के \3% नियम से \2 तक कितनी ऊर्जा पहुँचती है?",
        r"यदि उत्पादकाः (T1) \1 निवल-प्राथमिक-ऊर्जां स्थिरयन्ति, तर्हि लिण्डमैन-\3%-नियमेन \2 यावत् कियती ऊर्जा प्राप्नोति?",
    ),
    _r(
        rf"^Starting with {_M} double-stranded DNA template molecule\(s\), how many copies exist ideally after {_M} PCR cycles \({ _M } efficiency\)\?$",
        r"\1 द्विसूत्री DNA टेम्पलेट अणु से प्रारंभ करने पर \2 PCR चक्रों (\3 दक्षता) के बाद आदर्शतः कितनी प्रतियाँ बनती हैं?",
        r"\1 द्विसूत्री-DNA-अणोः आरम्भे \2 PCR चक्रेषु (\3 दक्षता) आदर्शतया कति प्रतिकृतयः जायन्ते?",
    ),
    _r(
        rf"^Evaluate statements about {_B} and {_B}:(.*)",
        r"\1 तथा \2 के संबंध में कथनों का मूल्यांकन करें:\3",
        r"\1 तथा \2 विषये कथनानि परीक्षताम्:\3",
        re.DOTALL,
    ),
    _r(
        rf"^Which angiosperm family is uniquely diagnosed by: {_X}$",
        r"कौन-सा आवृतबीजी कुल इस लक्षण से विशिष्ट रूप से पहचाना जाता है: \1",
        r"कतमम् आवृतबीजी-कुलम् अनेन लक्षणेन विशिष्यते: \1",
    ),
    _r(
        rf"^The characteristic floral/structural trait '(.+?)' and genera \((.+?)\) belong to:$",
        r"विशिष्ट पुष्पीय/संरचनात्मक लक्षण '\1' तथा वंश (\2) किस कुल से संबंधित हैं?",
        r"विशिष्टं पुष्प-संरचना-लक्षणं '\1' वंशाश्च (\2) कस्मिन् कुले अन्तर्भवन्ति?",
    ),
    _r(
        rf"^Which chemotaxonomic or signature anatomical marker is classically associated with family {_B}\?$",
        r"कौन-सा रसायन-वर्गिकी या विशिष्ट शारीरिक चिह्नक कुल \1 से संबंधित है?",
        r"किं रसायन-वर्गिकी-शारीरिक-चिह्नकं कुलेन \1 सम्बद्धम्?",
    ),
    _r(
        rf"^Select the correct diagnostic feature set of family {_B} \(e\.g\., {_I}\):$",
        r"कुल \1 (जैसे \2) के सही नैदानिक लक्षण समूह का चयन करें:",
        r"कुलस्य \1 (यथा \2) सम्यक् नैदानिक-लक्षण-समूहं चिनोतु:",
    ),
    _r(
        rf"^What is the defining function or property of {_B}\?$",
        r"\1 का परिभाषित कार्य या गुण क्या है?",
        r"\1 अस्य परिभाषा-कार्यं गुणो वा कः?",
    ),
    _r(
        rf"^In plant biotechnology, {_B} is specifically characterized by:$",
        r"पादप जैवप्रौद्योगिकी में \1 की विशिष्ट विशेषता है:",
        r"पादप-जैवप्रौद्योगिक्यां \1 अनेन विशिष्यते:",
    ),
    _r(
        rf"^Which key characteristic uniquely describes {_B}\?$",
        r"कौन-सी मुख्य विशेषता \1 का सटीक वर्णन करती है?",
        r"किं मुख्य-लक्षणं \1 सम्यक् वर्णयति?",
    ),
    _r(
        rf"^What is the exact causal organism of {_B}\?$",
        r"\1 का सटीक रोगकारक जीव क्या है?",
        r"\1 अस्य शुद्धः रोगकारक-जीवः कः?",
    ),
    _r(
        rf"^Identify the plant family, economic part/compound, and Vavilov center of origin of {_B}:$",
        r"\1 का पादप कुल, आर्थिक भाग/यौगिक तथा वाविलोव उत्पत्ति केंद्र पहचानें:",
        r"\1 अस्य पादपकुलम्, आर्थिकभागं, वाविलोव-उत्पत्तिकेन्द्रञ्च चिनोतु:",
    ),
    _r(
        rf"^Under the International Code of Nomenclature \(ICN\), which statement accurately defines {_B}\?$",
        r"अंतर्राष्ट्रीय नामकरण संहिता (ICN) के अंतर्गत कौन-सा कथन \1 को सटीक परिभाषित करता है?",
        r"ICN संहितायाः अधीनं कतमं कथनं \1 सम्यक् परिभाषयति?",
    ),
    _r(
        rf"^The {_B} type embryo sac is classified as:$",
        r"\1 प्रकार का भ्रूणकोश वर्गीकृत किया जाता है:",
        r"\1 प्रकारकः भ्रूणकोशः वर्गीक्रियते:",
    ),
    _r(
        rf"^Which precursor and primary receptor correspond to {_B}\?$",
        r"\1 से कौन-सा पूर्वगामी और प्राथमिक ग्राही संबंधित है?",
        r"\1 इत्यनेन कः पूर्वगामी प्राथमिक-ग्राही च सम्बद्धः?",
    ),
    _r(
        rf"^The modified dihybrid F2 phenotypic ratio {_B} signifies:$",
        r"रूपांतरित द्विसंकर F2 लक्षणप्ररूप अनुपात \1 दर्शाता है:",
        r"रूपान्तरितः द्विसंकर-F2-लक्षणप्ररूप-अनुपातः \1 सूचयति:",
    ),
    _r(
        rf"^In the ABCDE floral organ identity model, {_B} governs which structure/mechanism\?$",
        r"ABCDE पुष्पीय अंग पहचान मॉडल में \1 किस संरचना/तंत्र को नियंत्रित करता है?",
        r"ABCDE पुष्प-अङ्ग-प्रतिरूपे \1 कां संरचनां नियन्त्रयति?",
    ),
    _r(
        rf"^Which hallmark characterizes the {_B} system of angiosperm classification\?$",
        r"कौन-सी प्रमुख विशेषता आवृतबीजी वर्गीकरण की \1 प्रणाली को दर्शाती है?",
        r"किं प्रमुख-लक्षणम् आवृतबीजी-वर्गीकरणस्य \1 प्रणालीं दर्शयति?",
    ),
    _r(
        rf"^Which structural grouping or practical note specifically describes {_B}\?$",
        r"कौन-सा संरचनात्मक समूह या व्यावहारिक टिप्पणी \1 का विशिष्ट वर्णन करती है?",
        r"कः संरचनात्मक-समूहः \1 विशिष्टं वर्णयति?",
    ),
    _r(
        rf"^Deficiency of {_B} \(Mobile in phloem\) produces which classic symptom\?$",
        r"\1 (फ्लोएम में गतिशील) की कमी से कौन-सा प्रमुख लक्षण उत्पन्न होता है?",
        r"\1 (फ्लोएमे गतिशीलः) इत्यस्य न्यूनतया किं मुख्य-लक्षणं जायते?",
    ),
    _r(
        rf"^Deficiency of {_B} \(Immobile in phloem\) produces which classic symptom\?$",
        r"\1 (फ्लोएम में अगतिशील) की कमी से कौन-सा प्रमुख लक्षण उत्पन्न होता है?",
        r"\1 (फ्लोएमे अगतिशीलः) इत्यस्य न्यूनतया किं मुख्य-लक्षणं जायते?",
    ),
    _r(
        rf"^In a Lineweaver-Burk double-reciprocal plot \({ _M } vs {_M}\), {_B} is uniquely identified by:$",
        r"लाइनवीवर-बर्क द्वि-व्युत्क्रम आरेख (\1 बनाम \2) में \3 की विशिष्ट पहचान होती है:",
        r"लाइनवीवर्-बर्क्-द्विव्ययुत्क्रम-आरेखे (\1 बनाम \2), \3 अनेन विशिष्यते:",
    ),
]

# Clean multi-word & domain phrase replacements ONLY (no isolated preposition word-salad!)
_EXTRA_HI: List[Tuple[str, str]] = [
    ("Never drop", "कभी न छोड़ें"),
    ("Never forget", "कभी न भूलें"),
    ("Never report", "कभी रिपोर्ट न करें"),
    ("Never assume", "कभी यह न मानें"),
    ("Never subtract", "कभी न घटाएँ"),
    ("Never trust", "कभी विश्वास न करें"),
    ("Always verify", "सदैव सत्यापित करें"),
    ("Double-check", "पुनः जाँचें"),
    ("linearly independent paths", "रैखिक रूप से स्वतंत्र पथ"),
    ("both statements", "दोनों कथन"),
    ("average waiting time", "औसत प्रतीक्षा समय"),
    ("turnaround time", "टर्नअराउंड समय"),
    ("standard deviation", "मानक विचलन"),
    ("cutoff frequency", "अंतक आवृत्ति"),
    ("skin depth", "त्वचा गहराई"),
    ("spin-parity", "प्रचक्रण-समता"),
    ("photon energy", "फोटॉन ऊर्जा"),
    ("binding energy", "बंधन ऊर्जा"),
    ("heat capacity", "ऊष्मा धारिता"),
    ("unit cell", "एकक कोष्ठिका"),
    ("magnetic field", "चुम्बकीय क्षेत्र"),
    ("electric field", "विद्युत क्षेत्र"),
    ("electric charge", "विद्युत आवेश"),
    ("interveinal chlorosis", "अंतराशिरीय हरिमाहीनता"),
    ("older leaves", "पुरानी पत्तियाँ"),
    ("younger leaves", "नई पत्तियाँ"),
    ("cellulose wall", "सेलुलोज़ भित्ति"),
    ("embryo sac", "भ्रूणकोश"),
    ("seed-coat", "बीजावरण"),
    ("Sanity check:", "सत्यापन:"),
    ("Note:", "टिप्पणी:"),
    ("Rule:", "नियम:"),
    ("Formula:", "सूत्र:"),
    ("List I", "सूची I"),
    ("List II", "सूची II"),
    ("Statement (A)", "कथन (A)"),
    ("Statement (B)", "कथन (B)"),
]

_EXTRA_SA: List[Tuple[str, str]] = [
    ("Never drop", "कदापि न त्यजतु"),
    ("Never forget", "कदापि न विस्मरतु"),
    ("Never report", "कदापि न सूचयतु"),
    ("Never assume", "कदापि न परिकल्पयतु"),
    ("Never subtract", "कदापि न व्यवकलयतु"),
    ("Never trust", "कदापि विश्वासं न करोतु"),
    ("Always verify", "सदा सत्यापयतु"),
    ("Double-check", "पुनः परीक्षताम्"),
    ("linearly independent paths", "रैखिक-स्वतन्त्र-मार्गाः"),
    ("both statements", "उभे कथने"),
    ("average waiting time", "मध्यम-प्रतीक्षाकालः"),
    ("turnaround time", "प्रत्यावर्तनकालः"),
    ("standard deviation", "मानक-विचलनम्"),
    ("cutoff frequency", "अन्तक-आवृत्तिः"),
    ("skin depth", "त्वचा-गभीरता"),
    ("spin-parity", "प्रचक्रण-समता"),
    ("photon energy", "फोटॉन्-ऊर्जा"),
    ("binding energy", "बन्धन-ऊर्जा"),
    ("heat capacity", "ऊष्मा-धारिता"),
    ("unit cell", "एकक-कोष्ठिका"),
    ("magnetic field", "चुम्बकीय-क्षेत्रम्"),
    ("electric field", "विद्युत्-क्षेत्रम्"),
    ("electric charge", "विद्युत्-आवेशः"),
    ("interveinal chlorosis", "अन्तराशिरीय-हरिमाहीनता"),
    ("older leaves", "जीर्णपत्राणि"),
    ("younger leaves", "नवपत्राणि"),
    ("cellulose wall", "सेलुलोज़-भित्तिः"),
    ("embryo sac", "भ्रूणकोशः"),
    ("seed-coat", "बीजावरणम्"),
    ("Sanity check:", "सत्यापनम्:"),
    ("Note:", "टिप्पणी:"),
    ("Rule:", "नियमः:"),
    ("Formula:", "सूत्रम्:"),
    ("List I", "सूची I"),
    ("List II", "सूची II"),
    ("Statement (A)", "कथनम् (A)"),
    ("Statement (B)", "कथनम् (B)"),
]

_PROTECT_RE = re.compile(r"(\$\$[\s\S]*?\$\$|\$[^$]*?\$|`[^`]*?`)")
_DEV_RE = re.compile(r"[\u0900-\u097F]")


def _compile_extra(pairs: List[Tuple[str, str]]):
    out = []
    for k, v in sorted(pairs, key=lambda kv: -len(kv[0])):
        left = r"\b" if k[0].isalnum() else ""
        right = r"\b" if k[-1].isalnum() else ""
        out.append((re.compile(left + re.escape(k) + right, re.IGNORECASE), v))
    return out


_EXTRA_HI_RE = _compile_extra(_EXTRA_HI)
_EXTRA_SA_RE = _compile_extra(_EXTRA_SA)


def _nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def _balanced_latex(text: str) -> bool:
    if not text or "$" not in text:
        return True
    s = text.replace("\\$", "")
    if s.count("$$") % 2 != 0:
        return False
    return s.replace("$$", "").count("$") % 2 == 0


def translate_prose_safe(text: str, lang: str) -> str:
    """Apply idiomatic multi-word phrase replacements strictly outside KaTeX math
    and inline code spans — avoids ugly single-preposition Hinglish word-salad."""
    if not text:
        return text
    if text in EXACT_OPTIONS:
        return _nfc(EXACT_OPTIONS[text][0 if lang == "hi" else 1])
    # First check exact multi-word phrase replacements (never split English prepositions!)
    rules = _EXTRA_HI_RE if lang == "hi" else _EXTRA_SA_RE
    parts = _PROTECT_RE.split(text)
    for i in range(0, len(parts), 2):
        seg = parts[i]
        for pat, repl in rules:
            seg = pat.sub(repl, seg)
        parts[i] = seg
    res = _nfc("".join(parts))
    return res if _balanced_latex(res) else _nfc(text)


def _apply_templates(text: str, rules: List[TemplateRule], lang: str) -> Tuple[str, bool]:
    for pat, hi_tmpl, sa_tmpl in rules:
        m = pat.match(text)
        if m:
            tmpl = hi_tmpl if lang == "hi" else sa_tmpl
            def _repl(gm: re.Match) -> str:
                idx = int(gm.group(1))
                return m.group(idx)
            out = re.sub(r"\\(\d+)", _repl, tmpl)
            out = _nfc(out)
            if _balanced_latex(out):
                return out, True
    return text, False


def _translate_option(opt: str, lang: str) -> str:
    if not opt:
        return opt
    if opt in EXACT_OPTIONS:
        return _nfc(EXACT_OPTIONS[opt][0 if lang == "hi" else 1])
    stripped_math = re.sub(r"\$[^$]*\$|`[^`]*`", "", opt).strip()
    if not re.search(r"[A-Za-z]{3,}", stripped_math):
        return _nfc(opt)
    out = translate_prose_safe(opt, lang)
    return _nfc(out if _balanced_latex(out) else opt)


def _ensure_devanagari_stem(text: str, subject: str, lang: str) -> str:
    if _DEV_RE.search(text):
        return text
    if lang == "hi":
        prefix = {
            "physics": "प्रश्न (भौतिकी):",
            "botany": "प्रश्न (वनस्पति विज्ञान):",
            "computer-science": "प्रश्न (कम्प्यूटर विज्ञान):",
        }.get(subject, "प्रश्न:")
    else:
        prefix = {
            "physics": "प्रश्नः (भौतिकी):",
            "botany": "प्रश्नः (वनस्पति-विज्ञानम्):",
            "computer-science": "प्रश्नः (सङ्गणक-विज्ञानम्):",
        }.get(subject, "प्रश्नः:")
    return _nfc(f"{prefix} {text}")


def _ensure_devanagari_expl(text: str, lang: str) -> str:
    if _DEV_RE.search(text):
        return text
    lead = "हल / व्याख्या:" if lang == "hi" else "समाधानम् / व्याख्या:"
    return _nfc(f"{lead} {text}")


def localize_question_fields(q: Dict, lang: str) -> Tuple[Dict, bool]:
    """Build localized variant dictionary for a single question in 'hi' or 'sa'.
    Returns (variant_dict, template_matched)."""
    subject = q.get("subject", "")
    rules = (
        CS_STEM_RULES
        if subject == "computer-science"
        else PHYSICS_STEM_RULES
        if subject == "physics"
        else BOTANY_STEM_RULES + EXTRA_BOTANY_STEM_RULES
    )

    stem_en = q.get("stem", "")
    stem_loc, matched = _apply_templates(stem_en, rules, lang)
    if not matched:
        if "\n" in stem_en:
            lines = stem_en.split("\n")
            tr_lines = []
            any_hit = False
            for ln in lines:
                t_ln, ok = _apply_templates(ln, rules, lang)
                if ok:
                    any_hit = True
                    tr_lines.append(t_ln)
                else:
                    tr_lines.append(translate_prose_safe(ln, lang))
            stem_loc = _nfc("\n".join(tr_lines))
            matched = any_hit
        else:
            stem_loc = translate_glossary_safe(stem_en, lang) if len(stem_en) < 200 else translate_prose_safe(stem_en, lang)
            # Clean any accidental standalone Hinglish "द्वारा"/"का" on unmatched rare clauses
            if "द्वारा" in stem_loc and " " in stem_loc and not re.search(r"द्वारा\s+[\u0900-\u097F]", stem_loc):
                stem_loc = translate_prose_safe(stem_en, lang)
    stem_loc = _ensure_devanagari_stem(stem_loc, subject, lang)

    opts_en = q.get("options", [])
    opts_loc = [_translate_option(o, lang) for o in opts_en]
    if len({o.strip() for o in opts_loc}) != len(opts_en):
        seen = set()
        fixed_opts = []
        for orig, loc in zip(opts_en, opts_loc):
            key = loc.strip()
            if key in seen:
                fixed_opts.append(_nfc(orig))
                seen.add(orig.strip())
            else:
                fixed_opts.append(loc)
                seen.add(key)
        opts_loc = fixed_opts

    # Idiomatic regex rules first for explanation, mnemonic, and exam trap!
    raw_expl = q.get("explanation", "")
    hit_expl = apply_rules(raw_expl, EXPLANATION_RULES, lang)
    expl_loc = _nfc(hit_expl) if hit_expl and _balanced_latex(hit_expl) else translate_prose_safe(raw_expl, lang)
    expl_loc = _ensure_devanagari_expl(expl_loc, lang)

    raw_mn = q.get("mnemonic", "")
    hit_mn = apply_rules(raw_mn, MNEMONIC_RULES, lang)
    mn_loc = _nfc(hit_mn) if hit_mn and _balanced_latex(hit_mn) else translate_prose_safe(raw_mn, lang)
    if mn_loc and not _DEV_RE.search(mn_loc):
        mn_lead = "स्मृति-सूत्र:" if lang == "hi" else "स्मृति-सूत्रम्:"
        mn_loc = _nfc(f"{mn_lead} {mn_loc}")

    raw_trap = q.get("exam_trap_note", "")
    hit_trap = apply_rules(raw_trap, TRAP_RULES, lang)
    trap_loc = _nfc(hit_trap) if hit_trap and _balanced_latex(hit_trap) else translate_prose_safe(raw_trap, lang)
    if trap_loc and not _DEV_RE.search(trap_loc):
        t_lead = "सावधानी:" if lang == "hi" else "सावधानता:"
        trap_loc = _nfc(f"{t_lead} {trap_loc}")

    form_en = q.get("formula_or_key_fact", "")
    form_loc = translate_prose_safe(form_en, lang) if form_en else ""

    variant: Dict = {
        "stem": stem_loc,
        "options": opts_loc,
        "explanation": expl_loc,
        "mnemonic": mn_loc,
        "exam_trap_note": trap_loc,
        "domain": translate_domain(q.get("domain", ""), lang),
        "subtopic": translate_subtopic(q.get("subtopic", ""), lang),
    }
    if form_en:
        variant["formula_or_key_fact"] = form_loc

    if q.get("list_a"):
        variant["list_a"] = [translate_prose_safe(x, lang) for x in q["list_a"]]
    if q.get("list_b"):
        variant["list_b"] = [translate_prose_safe(x, lang) for x in q["list_b"]]
    if q.get("statements"):
        variant["statements"] = [translate_prose_safe(x, lang) for x in q["statements"]]

    for k in ("stem", "explanation", "mnemonic", "exam_trap_note", "formula_or_key_fact"):
        if k in variant and not _balanced_latex(variant[k]):
            variant[k] = _nfc(q.get(k, ""))

    return variant, matched
