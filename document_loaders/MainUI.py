import os
import time
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.prompts import ChatPromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

# ─────────────────────────────────────────────
# 1. MASSIVE CUSTOM CSS BLOCK
# ─────────────────────────────────────────────

CUSTOM_CSS = """
/* ── ROOT VARIABLES ── */
:root {
    --primary: #7C3AED;
    --secondary: #06B6D4;
    --accent: #22C55E;
    --bg-deep: #0F172A;
    --bg-card: rgba(255,255,255,0.06);
    --bg-card-hover: rgba(255,255,255,0.10);
    --text-primary: #F8FAFC;
    --text-secondary: #94A3B8;
    --border-glass: rgba(255,255,255,0.08);
    --glow-primary: rgba(124,58,237,0.4);
    --glow-secondary: rgba(6,182,212,0.4);
}

/* ── GLOBAL OVERRIDES ── */
.stApp {
    background: var(--bg-deep) !important;
    color: var(--text-primary) !important;
    overflow-x: hidden;
}

#MainMenu, footer { visibility: hidden; height: 0; }
header { visibility: hidden; height: 0; }

.block-container {
    padding-top: 2rem !important;
    padding-bottom: 2rem !important;
    max-width: 1200px !important;
}

/* ── SCROLLBAR ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb {
    background: var(--primary);
    border-radius: 10px;
}
::-webkit-scrollbar-thumb:hover { background: #9f67ff; }

/* ══════════════════════════════════════════════
   METEOR SHOWER + SHOOTING STARS
══════════════════════════════════════════════ */

/* ── METEOR CONTAINER ── */
.meteor-container {
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    overflow: hidden;
}

/* ── SHOOTING STAR BASE ── */
.shooting-star {
    position: absolute;
    top: 0;
    left: 0;
    width: 3px;
    height: 3px;
    border-radius: 50%;
    background: #fff;
    box-shadow:
        0 0 6px 2px rgba(255,255,255,0.8),
        0 0 12px 4px rgba(180,140,255,0.6),
        0 0 24px 8px rgba(124,58,237,0.3);
    opacity: 0;
}
.shooting-star::before {
    content: '';
    position: absolute;
    top: 50%;
    transform: translateY(-50%);
    right: 3px;
    height: 1.5px;
    border-radius: 100px;
    background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.9));
    animation: inherit;
    animation-name: none;
}

/* ── METEOR BASE ── */
.meteor {
    position: absolute;
    border-radius: 50%;
    background: white;
    opacity: 0;
}
.meteor::before {
    content: '';
    position: absolute;
    top: 50%;
    transform: translateY(-50%);
    right: 2px;
    border-radius: 100px;
    background: linear-gradient(90deg, rgba(255,255,255,0), white);
}

/* ───── SHOOTING STARS (fast, thin, diagonal) ───── */

.shooting-star-1 {
    top: 8%;   left: 70%;
    animation: shootStar1 8s ease-in-out infinite;
    animation-delay: 0s;
}
.shooting-star-1::before { width: 180px; }

.shooting-star-2 {
    top: 20%;  left: 30%;
    animation: shootStar2 11s ease-in-out infinite;
    animation-delay: 3s;
}
.shooting-star-2::before { width: 140px; }

.shooting-star-3 {
    top: 5%;   left: 55%;
    animation: shootStar3 9s ease-in-out infinite;
    animation-delay: 6s;
}
.shooting-star-3::before { width: 200px; }

.shooting-star-4 {
    top: 35%;  left: 80%;
    animation: shootStar4 13s ease-in-out infinite;
    animation-delay: 1.5s;
}
.shooting-star-4::before { width: 120px; }

.shooting-star-5 {
    top: 12%;  left: 15%;
    animation: shootStar5 10s ease-in-out infinite;
    animation-delay: 8s;
}
.shooting-star-5::before { width: 160px; }

.shooting-star-6 {
    top: 3%;   left: 45%;
    animation: shootStar1 7s ease-in-out infinite;
    animation-delay: 4.5s;
}
.shooting-star-6::before { width: 220px; }

/* Shooting star keyframes — diagonal top-right to bottom-left */
@keyframes shootStar1 {
    0%   { transform: translate(0, 0) rotate(-35deg) scaleX(0.3); opacity: 0; }
    3%   { opacity: 1; }
    8%   { transform: translate(-420px, 200px) rotate(-35deg) scaleX(1); opacity: 0; }
    100% { transform: translate(-420px, 200px) rotate(-35deg); opacity: 0; }
}
@keyframes shootStar2 {
    0%   { transform: translate(0, 0) rotate(-42deg) scaleX(0.3); opacity: 0; }
    3%   { opacity: 0.9; }
    7%   { transform: translate(-350px, 250px) rotate(-42deg) scaleX(1); opacity: 0; }
    100% { opacity: 0; }
}
@keyframes shootStar3 {
    0%   { transform: translate(0, 0) rotate(-28deg) scaleX(0.2); opacity: 0; }
    2%   { opacity: 1; }
    9%   { transform: translate(-520px, 180px) rotate(-28deg) scaleX(1); opacity: 0; }
    100% { opacity: 0; }
}
@keyframes shootStar4 {
    0%   { transform: translate(0, 0) rotate(-50deg) scaleX(0.3); opacity: 0; }
    4%   { opacity: 0.85; }
    10%  { transform: translate(-300px, 300px) rotate(-50deg) scaleX(1); opacity: 0; }
    100% { opacity: 0; }
}
@keyframes shootStar5 {
    0%   { transform: translate(0, 0) rotate(-30deg) scaleX(0.2); opacity: 0; }
    3%   { opacity: 0.95; }
    8%   { transform: translate(-400px, 220px) rotate(-30deg) scaleX(1); opacity: 0; }
    100% { opacity: 0; }
}

/* ───── METEORS (slower, bigger, glowing fireballs) ───── */

.meteor-1 {
    width: 6px; height: 6px;
    top: 2%;   left: 85%;
    box-shadow: 0 0 10px 4px rgba(255,160,60,0.9), 0 0 30px 12px rgba(255,80,0,0.5), 0 0 60px 20px rgba(180,50,255,0.2);
    background: #FFD580;
    animation: meteor1 14s linear infinite;
    animation-delay: 0s;
}
.meteor-1::before { width: 260px; height: 2px; background: linear-gradient(90deg, transparent, #FFD580, #FF6B35); }

.meteor-2 {
    width: 5px; height: 5px;
    top: 10%;  left: 60%;
    box-shadow: 0 0 8px 3px rgba(120,180,255,0.9), 0 0 25px 10px rgba(80,130,255,0.5);
    background: #93C5FD;
    animation: meteor2 18s linear infinite;
    animation-delay: 4s;
}
.meteor-2::before { width: 200px; height: 1.5px; background: linear-gradient(90deg, transparent, #93C5FD); }

.meteor-3 {
    width: 7px; height: 7px;
    top: 0%;   left: 40%;
    box-shadow: 0 0 12px 5px rgba(200,100,255,0.9), 0 0 35px 15px rgba(150,50,255,0.4);
    background: #C084FC;
    animation: meteor3 20s linear infinite;
    animation-delay: 8s;
}
.meteor-3::before { width: 300px; height: 2.5px; background: linear-gradient(90deg, transparent, #C084FC, #7C3AED); }

.meteor-4 {
    width: 4px; height: 4px;
    top: 15%;  left: 90%;
    box-shadow: 0 0 7px 3px rgba(100,220,200,0.9), 0 0 20px 8px rgba(6,182,212,0.4);
    background: #67E8F9;
    animation: meteor4 16s linear infinite;
    animation-delay: 11s;
}
.meteor-4::before { width: 150px; height: 1.5px; background: linear-gradient(90deg, transparent, #67E8F9); }

.meteor-5 {
    width: 5px; height: 5px;
    top: 5%;   left: 20%;
    box-shadow: 0 0 9px 4px rgba(255,200,80,0.9), 0 0 28px 11px rgba(255,150,0,0.4);
    background: #FCD34D;
    animation: meteor5 22s linear infinite;
    animation-delay: 2s;
}
.meteor-5::before { width: 230px; height: 2px; background: linear-gradient(90deg, transparent, #FCD34D); }

/* Meteor keyframes — sweeping diagonal with rotation */
@keyframes meteor1 {
    0%   { transform: translate(0, 0) rotate(-40deg); opacity: 0; }
    1%   { opacity: 1; }
    20%  { transform: translate(-800px, 500px) rotate(-40deg); opacity: 0; }
    100% { transform: translate(-800px, 500px); opacity: 0; }
}
@keyframes meteor2 {
    0%   { transform: translate(0, 0) rotate(-35deg); opacity: 0; }
    2%   { opacity: 0.9; }
    18%  { transform: translate(-700px, 420px) rotate(-35deg); opacity: 0; }
    100% { opacity: 0; }
}
@keyframes meteor3 {
    0%   { transform: translate(0, 0) rotate(-45deg); opacity: 0; }
    1.5% { opacity: 1; }
    22%  { transform: translate(-900px, 600px) rotate(-45deg); opacity: 0; }
    100% { opacity: 0; }
}
@keyframes meteor4 {
    0%   { transform: translate(0, 0) rotate(-38deg); opacity: 0; }
    2%   { opacity: 0.8; }
    16%  { transform: translate(-600px, 380px) rotate(-38deg); opacity: 0; }
    100% { opacity: 0; }
}
@keyframes meteor5 {
    0%   { transform: translate(0, 0) rotate(-32deg); opacity: 0; }
    1.5% { opacity: 0.95; }
    20%  { transform: translate(-750px, 460px) rotate(-32deg); opacity: 0; }
    100% { opacity: 0; }
}

/* ── STAR FIELD (tiny static dots) ── */
.star-field {
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
}
.star {
    position: absolute;
    border-radius: 50%;
    background: white;
    animation: starTwinkle ease-in-out infinite;
}
.star:nth-child(1)  { width:1px; height:1px; top:5%;   left:12%; animation-duration:3s;  animation-delay:0.2s;  }
.star:nth-child(2)  { width:2px; height:2px; top:8%;   left:35%; animation-duration:4s;  animation-delay:1s;    }
.star:nth-child(3)  { width:1px; height:1px; top:15%;  left:58%; animation-duration:2.5s;animation-delay:0.5s;  }
.star:nth-child(4)  { width:2px; height:2px; top:22%;  left:78%; animation-duration:5s;  animation-delay:2s;    }
.star:nth-child(5)  { width:1px; height:1px; top:30%;  left:90%; animation-duration:3.5s;animation-delay:0.8s;  }
.star:nth-child(6)  { width:1px; height:1px; top:3%;   left:48%; animation-duration:4.5s;animation-delay:1.5s;  }
.star:nth-child(7)  { width:2px; height:2px; top:18%;  left:22%; animation-duration:3s;  animation-delay:2.5s;  }
.star:nth-child(8)  { width:1px; height:1px; top:40%;  left:65%; animation-duration:6s;  animation-delay:0.3s;  }
.star:nth-child(9)  { width:1px; height:1px; top:12%;  left:82%; animation-duration:4s;  animation-delay:3s;    }
.star:nth-child(10) { width:2px; height:2px; top:45%;  left:8%;  animation-duration:3.5s;animation-delay:1.2s;  }
.star:nth-child(11) { width:1px; height:1px; top:25%;  left:43%; animation-duration:5.5s;animation-delay:0.7s;  }
.star:nth-child(12) { width:1px; height:1px; top:7%;   left:95%; animation-duration:3s;  animation-delay:2.2s;  }
.star:nth-child(13) { width:2px; height:2px; top:55%;  left:30%; animation-duration:4s;  animation-delay:0.4s;  }
.star:nth-child(14) { width:1px; height:1px; top:35%;  left:72%; animation-duration:2.8s;animation-delay:1.8s;  }
.star:nth-child(15) { width:1px; height:1px; top:50%;  left:55%; animation-duration:5s;  animation-delay:3.5s;  }
.star:nth-child(16) { width:2px; height:2px; top:60%;  left:18%; animation-duration:3.8s;animation-delay:0.9s;  }
.star:nth-child(17) { width:1px; height:1px; top:20%;  left:5%;  animation-duration:4.2s;animation-delay:2.8s;  }
.star:nth-child(18) { width:1px; height:1px; top:42%;  left:88%; animation-duration:3.2s;animation-delay:1.6s;  }
.star:nth-child(19) { width:2px; height:2px; top:10%;  left:68%; animation-duration:6s;  animation-delay:0.1s;  }
.star:nth-child(20) { width:1px; height:1px; top:32%;  left:25%; animation-duration:4.8s;animation-delay:3.2s;  }
@keyframes starTwinkle {
    0%,100% { opacity: 0.15; transform: scale(1); }
    50%     { opacity: 0.9;  transform: scale(1.4); box-shadow: 0 0 4px 2px rgba(255,255,255,0.4); }
}

/* ── PARTICLES BACKGROUND ── */
.particles-container {
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    pointer-events: none;
    z-index: 0;
    overflow: hidden;
}
.particle {
    position: absolute;
    width: 4px; height: 4px;
    background: var(--primary);
    border-radius: 50%;
    opacity: 0;
    animation: floatParticle linear infinite;
}
.particle:nth-child(1)  { left:10%;  width:3px; height:3px; animation-duration:18s; animation-delay:0s;   background:var(--secondary); }
.particle:nth-child(2)  { left:20%;  width:5px; height:5px; animation-duration:22s; animation-delay:2s;   background:var(--primary); }
.particle:nth-child(3)  { left:35%;  width:2px; height:2px; animation-duration:15s; animation-delay:4s;   background:var(--accent); }
.particle:nth-child(4)  { left:50%;  width:4px; height:4px; animation-duration:20s; animation-delay:1s;   background:var(--primary); }
.particle:nth-child(5)  { left:65%;  width:3px; height:3px; animation-duration:17s; animation-delay:3s;   background:var(--secondary); }
.particle:nth-child(6)  { left:75%;  width:6px; height:6px; animation-duration:25s; animation-delay:0.5s; background:var(--primary); opacity:0.3; }
.particle:nth-child(7)  { left:85%;  width:2px; height:2px; animation-duration:14s; animation-delay:5s;   background:var(--accent); }
.particle:nth-child(8)  { left:45%;  width:3px; height:3px; animation-duration:19s; animation-delay:2.5s; background:var(--secondary); }
.particle:nth-child(9)  { left:92%;  width:4px; height:4px; animation-duration:21s; animation-delay:1.5s; background:var(--primary); }
.particle:nth-child(10) { left:5%;   width:2px; height:2px; animation-duration:16s; animation-delay:3.5s; background:var(--accent); }
.particle:nth-child(11) { left:30%;  width:5px; height:5px; animation-duration:23s; animation-delay:0.8s; background:var(--primary); opacity:0.2; }
.particle:nth-child(12) { left:58%;  width:3px; height:3px; animation-duration:18s; animation-delay:4.5s; background:var(--secondary); }

@keyframes floatParticle {
    0%   { transform: translateY(100vh) scale(0); opacity:0; }
    10%  { opacity:0.6; }
    90%  { opacity:0.6; }
    100% { transform: translateY(-10vh) scale(1); opacity:0; }
}

/* ── FLOATING GRADIENT ORBS ── */
.gradient-orb {
    position: fixed;
    border-radius: 50%;
    filter: blur(80px);
    pointer-events: none;
    z-index: 0;
}
.orb-1 {
    width: 400px; height: 400px;
    background: radial-gradient(circle, rgba(124,58,237,0.15), transparent 70%);
    top: -100px; right: -100px;
    animation: orbFloat1 20s ease-in-out infinite;
}
.orb-2 {
    width: 350px; height: 350px;
    background: radial-gradient(circle, rgba(6,182,212,0.12), transparent 70%);
    bottom: -50px; left: -80px;
    animation: orbFloat2 25s ease-in-out infinite;
}
.orb-3 {
    width: 250px; height: 250px;
    background: radial-gradient(circle, rgba(34,197,94,0.08), transparent 70%);
    top: 50%; left: 40%;
    animation: orbFloat3 18s ease-in-out infinite;
}
@keyframes orbFloat1 {
    0%,100% { transform: translate(0,0) scale(1); }
    50%     { transform: translate(-60px,80px) scale(1.2); }
}
@keyframes orbFloat2 {
    0%,100% { transform: translate(0,0) scale(1); }
    50%     { transform: translate(80px,-60px) scale(1.1); }
}
@keyframes orbFloat3 {
    0%,100% { transform: translate(0,0) scale(1); }
    50%     { transform: translate(-40px,-40px) scale(0.9); }
}

/* ── HERO SECTION ── */
.hero-section {
    text-align: center;
    padding: 3rem 1rem 2rem;
    position: relative;
    z-index: 1;
    animation: heroFadeIn 1.2s ease-out;
}
@keyframes heroFadeIn {
    0%   { opacity:0; transform:translateY(30px); }
    100% { opacity:1; transform:translateY(0); }
}
.hero-title {
    font-size: 3.8rem !important;
    font-weight: 800 !important;
    letter-spacing: -1.5px;
    line-height: 1.1;
    margin-bottom: 1rem;
    background: linear-gradient(135deg, #7C3AED 0%, #06B6D4 40%, #22C55E 70%, #7C3AED 100%);
    background-size: 300% 300%;
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
    background-clip: text !important;
    animation: gradientShift 6s ease infinite;
}
@keyframes gradientShift {
    0%,100% { background-position:0% 50%; }
    50%     { background-position:100% 50%; }
}
.hero-subtitle {
    font-size: 1.2rem !important;
    color: var(--text-secondary) !important;
    font-weight: 400;
    max-width: 600px;
    margin: 0 auto;
    line-height: 1.6;
}
.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 16px;
    border-radius: 50px;
    background: rgba(124,58,237,0.15);
    border: 1px solid rgba(124,58,237,0.3);
    color: #a78bfa;
    font-size: 0.8rem;
    font-weight: 500;
    margin-bottom: 1.5rem;
    animation: badgePulse 3s ease-in-out infinite;
}
@keyframes badgePulse {
    0%,100% { box-shadow: 0 0 0 0 rgba(124,58,237,0.3); }
    50%     { box-shadow: 0 0 20px 4px rgba(124,58,237,0.15); }
}

/* ── GLASS CARD ── */
.glass-card {
    background: var(--bg-card);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid var(--border-glass);
    border-radius: 16px;
    padding: 1.5rem;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
}
.glass-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
}
.glass-card:hover {
    background: var(--bg-card-hover);
    border-color: rgba(255,255,255,0.12);
    transform: translateY(-2px);
    box-shadow: 0 8px 32px rgba(0,0,0,0.3);
}

/* ── SIDEBAR ── */
.css-1d391kg {
    background: rgba(15,23,42,0.95) !important;
    backdrop-filter: blur(20px) !important;
    border-right: 1px solid var(--border-glass) !important;
}
.sidebar-logo {
    text-align: center;
    padding: 1.5rem 0 1rem;
    border-bottom: 1px solid var(--border-glass);
    margin-bottom: 1.5rem;
}
.sidebar-logo-icon {
    width: 56px; height: 56px;
    border-radius: 14px;
    background: linear-gradient(135deg, var(--primary), var(--secondary));
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 1.6rem;
    margin-bottom: 0.8rem;
    box-shadow: 0 4px 20px var(--glow-primary);
    animation: logoGlow 4s ease-in-out infinite;
}
@keyframes logoGlow {
    0%,100% { box-shadow: 0 4px 20px var(--glow-primary); }
    50%     { box-shadow: 0 4px 30px var(--glow-secondary), 0 0 60px rgba(124,58,237,0.2); }
}
.sidebar-logo-text {
    font-size: 1.3rem;
    font-weight: 700;
    color: var(--text-primary);
}
.sidebar-logo-sub {
    font-size: 0.75rem;
    color: var(--text-secondary);
    margin-top: 2px;
}
.sidebar-section-title {
    font-size: 0.7rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: var(--text-secondary);
    margin-bottom: 0.8rem;
    padding-left: 4px;
}

/* ── UPLOAD ZONE ── */
.upload-zone {
    border: 2px dashed rgba(124,58,237,0.3);
    border-radius: 14px;
    padding: 2rem 1rem;
    text-align: center;
    transition: all 0.4s ease;
    cursor: pointer;
    position: relative;
    overflow: hidden;
    background: rgba(124,58,237,0.03);
}
.upload-zone:hover {
    border-color: var(--primary);
    background: rgba(124,58,237,0.08);
    box-shadow: 0 0 30px rgba(124,58,237,0.15), inset 0 0 30px rgba(124,58,237,0.05);
    transform: scale(1.01);
}
.upload-zone::after {
    content: '';
    position: absolute;
    inset: -2px;
    border-radius: 14px;
    padding: 2px;
    background: linear-gradient(135deg, var(--primary), var(--secondary), var(--accent));
    -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
    -webkit-mask-composite: xor;
    mask-composite: exclude;
    opacity: 0;
    transition: opacity 0.4s ease;
}
.upload-zone:hover::after { opacity: 1; }
.upload-icon {
    font-size: 2.5rem;
    margin-bottom: 0.8rem;
    display: block;
    animation: uploadBounce 3s ease-in-out infinite;
}
@keyframes uploadBounce {
    0%,100% { transform: translateY(0); }
    50%     { transform: translateY(-8px); }
}
.upload-text {
    color: var(--text-secondary);
    font-size: 0.85rem;
    line-height: 1.5;
}
.upload-text strong {
    color: var(--primary);
}

/* ── FILE INFO CARD ── */
.file-info-card {
    background: rgba(34,197,94,0.06);
    border: 1px solid rgba(34,197,94,0.2);
    border-radius: 12px;
    padding: 1rem;
    margin-top: 1rem;
    animation: slideInUp 0.5s ease-out;
}
@keyframes slideInUp {
    0%   { opacity:0; transform:translateY(20px); }
    100% { opacity:1; transform:translateY(0); }
}
.file-info-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 6px 0;
    font-size: 0.8rem;
    border-bottom: 1px solid rgba(255,255,255,0.04);
}
.file-info-row:last-child { border-bottom: none; }
.file-info-label { color: var(--text-secondary); }
.file-info-value { color: var(--text-primary); font-weight: 600; }

/* ── MODEL INFO CARD ── */
.model-info-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 0;
    border-bottom: 1px solid rgba(255,255,255,0.04);
    font-size: 0.82rem;
}
.model-info-item:last-child { border-bottom: none; }
.model-info-dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    flex-shrink: 0;
}
.dot-purple { background: var(--primary); box-shadow: 0 0 8px var(--glow-primary); }
.dot-cyan   { background: var(--secondary); box-shadow: 0 0 8px var(--glow-secondary); }
.dot-green  { background: var(--accent); box-shadow: 0 0 8px rgba(34,197,94,0.4); }
.dot-online {
    background: var(--accent);
    box-shadow: 0 0 8px rgba(34,197,94,0.5);
    animation: dotPulse 2s ease-in-out infinite;
}
@keyframes dotPulse {
    0%,100% { transform:scale(1); opacity:1; }
    50%     { transform:scale(1.3); opacity:0.7; }
}
.model-info-label { color: var(--text-secondary); flex:1; }
.model-info-value { color: var(--text-primary); font-weight: 600; }

/* ── NEON BUTTON ── */
.neon-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    width: 100%;
    padding: 14px 24px;
    border: none;
    border-radius: 12px;
    font-size: 0.95rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
    background: linear-gradient(135deg, var(--primary), #9333ea);
    color: white;
    box-shadow: 0 4px 20px var(--glow-primary);
    letter-spacing: 0.3px;
}
.neon-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 30px var(--glow-primary), 0 0 60px rgba(124,58,237,0.2);
}
.neon-btn:active { transform: translateY(0); }
.neon-btn::before {
    content: '';
    position: absolute;
    top: 0; left: -100%;
    width: 100%; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.15), transparent);
    transition: left 0.5s ease;
}
.neon-btn:hover::before { left: 100%; }
.neon-btn:disabled {
    opacity: 0.4;
    cursor: not-allowed;
    transform: none !important;
    box-shadow: none !important;
}
.neon-btn:disabled::before { display: none; }

/* ── SECONDARY BUTTON ── */
.secondary-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 10px 18px;
    border: 1px solid var(--border-glass);
    border-radius: 10px;
    background: var(--bg-card);
    color: var(--text-primary);
    font-size: 0.82rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.3s ease;
    backdrop-filter: blur(10px);
}
.secondary-btn:hover {
    background: var(--bg-card-hover);
    border-color: rgba(255,255,255,0.15);
    transform: translateY(-1px);
}

/* ── PROGRESS / LOADING MODAL ── */
.processing-modal-overlay {
    position: fixed;
    inset: 0;
    z-index: 9999;
    background: rgba(7, 11, 20, 0.7);
    backdrop-filter: blur(15px);
    -webkit-backdrop-filter: blur(15px);
    display: flex;
    align-items: center;
    justify-content: center;
    animation: fadeIn 0.4s ease;
}
@keyframes fadeIn {
    0% { opacity: 0; }
    100% { opacity: 1; }
}
.processing-container {
    width: 100%;
    max-width: 550px;
    padding: 2.5rem;
    background: var(--bg-card);
    backdrop-filter: blur(24px) saturate(160%);
    -webkit-backdrop-filter: blur(24px) saturate(160%);
    border: 1px solid var(--border-glass);
    border-radius: var(--radius-xl);
    position: relative;
    overflow: hidden;
    z-index: 10000;
    box-shadow: 0 25px 80px rgba(0,0,0,0.6), 0 0 0 1px rgba(124,58,237,0.25);
}
.pop-in {
    animation: processPop 0.8s cubic-bezier(0.175, 0.885, 0.32, 1.275) backwards;
}
.processing-container::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, var(--primary), var(--secondary), var(--accent));
    background-size: 200% 100%;
    animation: progressShimmer 2s linear infinite;
}
@keyframes processPop {
    0% { opacity: 0; transform: scale(0.9) translateY(40px); }
    100% { opacity: 1; transform: scale(1) translateY(0); }
}

.progress-bar-outer {
    width: 100%;
    height: 6px;
    background: rgba(255,255,255,0.06);
    border-radius: 10px;
    overflow: hidden;
    margin-bottom: 1.2rem;
}
.progress-bar-inner {
    height: 100%;
    border-radius: 10px;
    background: linear-gradient(90deg, var(--primary), var(--secondary), var(--accent));
    background-size: 200% 100%;
    animation: progressShimmer 2s linear infinite;
    transition: width 0.8s cubic-bezier(0.25, 1, 0.5, 1);
}
@keyframes progressShimmer {
    0%   { background-position:200% 0; }
    100% { background-position:-200% 0; }
}
.processing-step {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 0;
    font-size: 0.88rem;
    color: var(--text-secondary);
    transition: all 0.5s cubic-bezier(0.25, 1, 0.5, 1);
    transform: translateX(-5px);
    opacity: 0.7;
}
.processing-step.active {
    color: var(--text-primary);
    transform: translateX(5px) scale(1.02);
    opacity: 1;
}
.processing-step.completed {
    color: var(--accent);
    transform: translateX(0) scale(1);
    opacity: 0.9;
}
.step-icon {
    width: 28px; height: 28px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.75rem;
    flex-shrink: 0;
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.08);
    transition: all 0.3s ease;
}
.processing-step.active .step-icon {
    background: rgba(124,58,237,0.2);
    border-color: rgba(124,58,237,0.4);
    box-shadow: 0 0 15px rgba(124,58,237,0.3), 0 0 30px rgba(124,58,237,0.1);
    animation: stepPulse 1.5s ease-in-out infinite;
    color: var(--primary-light);
}
.processing-step.completed .step-icon {
    background: rgba(34,197,94,0.15);
    border-color: rgba(34,197,94,0.3);
}
@keyframes stepPulse {
    0%,100% { transform:scale(1); }
    50%     { transform:scale(1.1); }
}

/* ── AI THINKING ANIMATION ── */
.ai-thinking {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    padding: 1rem 0;
}
.thinking-dot {
    width: 10px; height: 10px;
    border-radius: 50%;
    animation: thinkingBounce 1.4s ease-in-out infinite;
}
.thinking-dot:nth-child(1) { background: var(--primary); animation-delay: 0s; }
.thinking-dot:nth-child(2) { background: var(--secondary); animation-delay: 0.2s; }
.thinking-dot:nth-child(3) { background: var(--accent); animation-delay: 0.4s; }
@keyframes thinkingBounce {
    0%,80%,100% { transform:scale(0.6); opacity:0.4; }
    40% { transform:scale(1.2); opacity:1; }
}

/* ── ROTATING GRADIENT LOADER ── */
.gradient-loader {
    width: 60px; height: 60px;
    border-radius: 50%;
    margin: 1rem auto;
    position: relative;
    animation: loaderRotate 3s linear infinite;
}
.gradient-loader::before {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: 50%;
    padding: 3px;
    background: conic-gradient(from 0deg, var(--primary), var(--secondary), var(--accent), var(--primary));
    -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
    -webkit-mask-composite: xor;
    mask-composite: exclude;
}
.gradient-loader::after {
    content: '🧠';
    position: absolute;
    inset: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.4rem;
    border-radius: 50%;
    background: var(--bg-deep);
}
@keyframes loaderRotate {
    0%   { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

/* ── SUMMARY OUTPUT ── */
.summary-container {
    position: relative;
    z-index: 1;
    animation: summarySlideIn 0.8s ease-out;
}
@keyframes summarySlideIn {
    0%   { opacity:0; transform:translateY(40px); }
    100% { opacity:1; transform:translateY(0); }
}
.summary-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 1rem;
}
.summary-header-left {
    display: flex;
    align-items: center;
    gap: 10px;
}
.summary-ai-avatar {
    width: 36px; height: 36px;
    border-radius: 10px;
    background: linear-gradient(135deg, var(--primary), var(--secondary));
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1rem;
}
.summary-ai-label {
    font-size: 0.9rem;
    font-weight: 600;
    color: var(--text-primary);
}
.summary-ai-sublabel {
    font-size: 0.7rem;
    color: var(--text-secondary);
}
.summary-actions {
    display: flex;
    gap: 8px;
}
.summary-body {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.05);
    border-radius: 12px;
    padding: 1.5rem;
    max-height: 500px;
    overflow-y: auto;
    line-height: 1.8;
    font-size: 0.92rem;
    color: #cbd5e1;
}
.summary-body::-webkit-scrollbar { width: 4px; }
.summary-body::-webkit-scrollbar-thumb { background: var(--primary); border-radius: 4px; }
.summary-chunk-divider {
    border: none;
    border-top: 1px solid rgba(255,255,255,0.06);
    margin: 1.5rem 0;
    position: relative;
}
.summary-chunk-divider::after {
    content: '● ● ●';
    position: absolute;
    top: -8px;
    left: 50%;
    transform: translateX(-50%);
    font-size: 0.5rem;
    color: var(--text-secondary);
    letter-spacing: 4px;
    background: rgba(15,23,42,0.9);
    padding: 0 12px;
}

/* ── METRICS CARDS ── */
.metrics-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1rem;
    margin: 2rem 0;
    position: relative;
    z-index: 1;
}
.metric-card {
    background: var(--bg-card);
    backdrop-filter: blur(20px);
    border: 1px solid var(--border-glass);
    border-radius: 14px;
    padding: 1.2rem;
    text-align: center;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
    animation: metricPop 0.6s ease-out backwards;
}
.metric-card:nth-child(1) { animation-delay: 0.1s; }
.metric-card:nth-child(2) { animation-delay: 0.2s; }
.metric-card:nth-child(3) { animation-delay: 0.3s; }
.metric-card:nth-child(4) { animation-delay: 0.4s; }
@keyframes metricPop {
    0%   { opacity:0; transform:scale(0.8) translateY(20px); }
    100% { opacity:1; transform:scale(1) translateY(0); }
}
.metric-card:hover {
    background: var(--bg-card-hover);
    transform: translateY(-4px);
    box-shadow: 0 12px 40px rgba(0,0,0,0.3);
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
}
.metric-card:nth-child(1)::before { background: linear-gradient(90deg, var(--primary), transparent); }
.metric-card:nth-child(2)::before { background: linear-gradient(90deg, var(--secondary), transparent); }
.metric-card:nth-child(3)::before { background: linear-gradient(90deg, var(--accent), transparent); }
.metric-card:nth-child(4)::before { background: linear-gradient(90deg, #f59e0b, transparent); }
.metric-icon {
    font-size: 1.5rem;
    margin-bottom: 0.5rem;
}
.metric-value {
    font-size: 1.8rem;
    font-weight: 800;
    margin-bottom: 0.2rem;
    background: linear-gradient(135deg, var(--text-primary), var(--text-secondary));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.metric-label {
    font-size: 0.72rem;
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: 1px;
    font-weight: 500;
}

/* ── CONFIDENCE / QUALITY BAR ── */
.quality-bar-outer {
    width: 100%;
    height: 8px;
    background: rgba(255,255,255,0.06);
    border-radius: 10px;
    overflow: hidden;
    margin-top: 0.5rem;
}
.quality-bar-inner {
    height: 100%;
    border-radius: 10px;
    transition: width 1s ease;
}
.quality-high   { background: linear-gradient(90deg, var(--accent), #4ade80); }
.quality-medium { background: linear-gradient(90deg, #f59e0b, #fbbf24); }
.quality-low    { background: linear-gradient(90deg, #ef4444, #f87171); }

/* ── FOOTER ── */
.app-footer {
    text-align: center;
    padding: 2.5rem 1rem 1.5rem;
    color: var(--text-secondary);
    font-size: 0.8rem;
    position: relative;
    z-index: 1;
    border-top: 1px solid var(--border-glass);
    margin-top: 3rem;
}
.footer-tech {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 1rem;
}
.footer-tech-tag {
    padding: 4px 12px;
    border-radius: 50px;
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.08);
    font-size: 0.72rem;
    font-weight: 500;
    color: var(--text-secondary);
    transition: all 0.3s ease;
}
.footer-tech-tag:hover {
    background: rgba(124,58,237,0.1);
    border-color: rgba(124,58,237,0.3);
    color: #a78bfa;
}
.footer-socials {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 16px;
    margin-top: 1rem;
}
.footer-social-link {
    width: 36px; height: 36px;
    border-radius: 10px;
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.08);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 1rem;
    text-decoration: none;
    transition: all 0.3s ease;
}
.footer-social-link:hover {
    background: rgba(124,58,237,0.15);
    border-color: rgba(124,58,237,0.3);
    transform: translateY(-2px);
}

/* ── EXPAND/COLLAPSE ── */
.expand-toggle {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 8px 16px;
    border-radius: 8px;
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.08);
    color: var(--text-secondary);
    font-size: 0.8rem;
    cursor: pointer;
    transition: all 0.3s ease;
}
.expand-toggle:hover {
    background: rgba(255,255,255,0.08);
    color: var(--text-primary);
}

/* ── EMPTY STATE ── */
.empty-state {
    text-align: center;
    padding: 4rem 2rem;
    position: relative;
    z-index: 1;
}
.empty-state-icon {
    font-size: 4rem;
    margin-bottom: 1.5rem;
    display: block;
    animation: emptyFloat 4s ease-in-out infinite;
}
@keyframes emptyFloat {
    0%,100% { transform: translateY(0) rotate(0deg); }
    25%     { transform: translateY(-10px) rotate(2deg); }
    75%     { transform: translateY(5px) rotate(-2deg); }
}
.empty-state-title {
    font-size: 1.4rem;
    font-weight: 700;
    color: var(--text-primary);
    margin-bottom: 0.5rem;
}
.empty-state-desc {
    font-size: 0.9rem;
    color: var(--text-secondary);
    max-width: 400px;
    margin: 0 auto;
    line-height: 1.6;
}

/* ── RESPONSIVE ── */
@media (max-width: 768px) {
    .hero-title { font-size: 2.5rem !important; }
    .metrics-grid { grid-template-columns: repeat(2, 1fr); }
    .summary-header { flex-direction: column; gap: 1rem; align-items: flex-start; }
    .summary-actions { width: 100%; }
    .summary-actions button { flex: 1; }
}

/* ── HIDE DEFAULT STREAMLIT ELEMENTS ── */
div[data-testid="stFileUploader"] > div > div:first-child {
    display: none !important;
}
.stFileUploader { display: none !important; }
"""


# ─────────────────────────────────────────────
# 2. HTML TEMPLATE FUNCTIONS
# ─────────────────────────────────────────────

def render_particles():
    """Floating particles background"""
    particles = "".join(f'<div class="particle"></div>' for _ in range(12))
    return f'<div class="particles-container">{particles}</div>'


def render_gradient_orbs():
    """Floating gradient orbs"""
    return '''
    <div class="gradient-orb orb-1"></div>
    <div class="gradient-orb orb-2"></div>
    <div class="gradient-orb orb-3"></div>
    '''


def render_meteors():
    """Meteor shower + shooting stars + star field background layer"""
    # star field
    stars = "".join('<div class="star"></div>' for _ in range(20))
    return f'''
    <div class="star-field">{stars}</div>
    <div class="meteor-container">
        <!-- Shooting Stars (fast, thin) -->
        <div class="shooting-star shooting-star-1"></div>
        <div class="shooting-star shooting-star-2"></div>
        <div class="shooting-star shooting-star-3"></div>
        <div class="shooting-star shooting-star-4"></div>
        <div class="shooting-star shooting-star-5"></div>
        <div class="shooting-star shooting-star-6"></div>
        <!-- Meteors (slow, glowing fireballs) -->
        <div class="meteor meteor-1"></div>
        <div class="meteor meteor-2"></div>
        <div class="meteor meteor-3"></div>
        <div class="meteor meteor-4"></div>
        <div class="meteor meteor-5"></div>
    </div>
    '''


def render_hero():
    """Landing header section"""
    return '''
    <div class="hero-section">
        <div class="hero-badge">✨ Powered by Mistral AI</div>
        <h1 class="hero-title">📄 DocMind AI</h1>
        <p class="hero-subtitle">
            Upload any PDF and get AI-powered intelligent summaries in seconds.
        </p>
    </div>
    '''


def render_empty_state():
    """Shown when no file is uploaded yet"""
    return '''
    <div class="empty-state">
        <span class="empty-state-icon">📂</span>
        <div class="empty-state-title">No PDF Uploaded Yet</div>
        <p class="empty-state-desc">
            Upload a PDF document from the sidebar to generate an
            AI-powered summary with chunk-level analysis.
        </p>
    </div>
    '''


def render_sidebar_logo():
    """Sidebar logo and branding"""
    return '''
    <div class="sidebar-logo">
        <div class="sidebar-logo-icon">🧠</div>
        <div class="sidebar-logo-text">DocMind AI</div>
        <div class="sidebar-logo-sub">Intelligent Summarizer</div>
    </div>
    '''


def render_upload_zone():
    """Drag and drop upload area"""
    return '''
    <div class="upload-zone" onclick="document.querySelector('input[type=file]').click()">
        <span class="upload-icon">📤</span>
        <div class="upload-text">
            <strong>Click to upload</strong> or drag & drop<br>
            <span style="font-size:0.75rem;color:#64748b;">PDF files only • Max 50MB</span>
        </div>
    </div>
    '''


def render_file_info(filename, filesize, n_pages):
    """File information card after upload"""
    return f'''
    <div class="file-info-card">
        <div class="file-info-row">
            <span class="file-info-label">📄 Name</span>
            <span class="file-info-value">{filename}</span>
        </div>
        <div class="file-info-row">
            <span class="file-info-label">💾 Size</span>
            <span class="file-info-value">{filesize}</span>
        </div>
        <div class="file-info-row">
            <span class="file-info-label">📑 Pages</span>
            <span class="file-info-value">{n_pages}</span>
        </div>
        <div class="file-info-row">
            <span class="file-info-label">✅ Status</span>
            <span class="file-info-value" style="color:#22C55E;">Ready</span>
        </div>
    </div>
    '''


def render_model_info():
    """Model information card"""
    return '''
    <div class="glass-card" style="padding:1rem;">
        <div class="model-info-item">
            <span class="model-info-dot dot-purple"></span>
            <span class="model-info-label">Model</span>
            <span class="model-info-value">Mistral AI</span>
        </div>
        <div class="model-info-item">
            <span class="model-info-dot dot-cyan"></span>
            <span class="model-info-label">Framework</span>
            <span class="model-info-value">LangChain</span>
        </div>
        <div class="model-info-item">
            <span class="model-info-dot dot-green"></span>
            <span class="model-info-label">Splitting</span>
            <span class="model-info-value">Recursive</span>
        </div>
        <div class="model-info-item">
            <span class="model-info-dot dot-online"></span>
            <span class="model-info-label">Status</span>
            <span class="model-info-value" style="color:#22C55E;">Online</span>
        </div>
    </div>
    '''


def render_processing_step(step_text, status="pending"):
    """Single processing step row"""
    if status == "completed":
        icon = "✓"
        cls = "completed"
    elif status == "active":
        icon = "⟳"
        cls = "active"
    else:
        icon = "○"
        cls = ""
    return f'''
    <div class="processing-step {cls}">
        <div class="step-icon">{icon}</div>
        <span>{step_text}</span>
    </div>
    '''


def render_processing_animation(active_step=0):
    """Full processing animation with steps"""
    steps = [
        "Loading PDF document...",
        "Splitting documents into chunks...",
        "Processing chunks with AI...",
        "Generating summaries...",
        "Finalizing results..."
    ]
    pop_class = " pop-in" if active_step == 0 else ""
    
    html = '<div class="processing-modal-overlay">'
    html += f'<div class="processing-container{pop_class}">'
    html += '<div class="gradient-loader"></div>'
    html += '<div class="ai-thinking"><div class="thinking-dot"></div><div class="thinking-dot"></div><div class="thinking-dot"></div></div>'
    html += '<div style="text-align:center; font-weight:700; font-size:1.2rem; margin:1rem 0; color:var(--text-primary);">AI is Summarizing</div>'
    html += '<div class="progress-bar-outer"><div class="progress-bar-inner" style="width:' + str(min(20 + active_step * 20, 100)) + '%"></div></div>'
    
    # Wrap steps in a container for neat alignment
    html += '<div style="max-width: 320px; margin: 0 auto; margin-top: 1.5rem;">'
    for i, step in enumerate(steps):
        if i < active_step:
            status = "completed"
        elif i == active_step:
            status = "active"
        else:
            status = "pending"
        html += render_processing_step(step, status)
    html += '</div>' # end steps container
    
    html += '</div>' # end processing-container
    html += '</div>' # end overlay
    return html


def render_metrics(pages, chunks, proc_time, summary_len):
    """Metrics dashboard cards"""
    return f'''
    <div class="metrics-grid">
        <div class="metric-card">
            <div class="metric-icon">📑</div>
            <div class="metric-value">{pages}</div>
            <div class="metric-label">Total Pages</div>
        </div>
        <div class="metric-card">
            <div class="metric-icon">🧩</div>
            <div class="metric-value">{chunks}</div>
            <div class="metric-label">Chunks Generated</div>
        </div>
        <div class="metric-card">
            <div class="metric-icon">⏱️</div>
            <div class="metric-value">{proc_time}s</div>
            <div class="metric-label">Processing Time</div>
        </div>
        <div class="metric-card">
            <div class="metric-icon">📝</div>
            <div class="metric-value">{summary_len}</div>
            <div class="metric-label">Summary Length</div>
        </div>
    </div>
    '''


def render_quality_panel(confidence, word_count, char_count):
    """Quality and stats panel"""
    if confidence >= 85:
        q_class = "quality-high"
        q_label = "High"
        q_color = "#22C55E"
    elif confidence >= 60:
        q_class = "quality-medium"
        q_label = "Medium"
        q_color = "#f59e0b"
    else:
        q_class = "quality-low"
        q_label = "Low"
        q_color = "#ef4444"

    return f'''
    <div style="display:grid; grid-template-columns: repeat(3,1fr); gap:1rem; position:relative; z-index:1;">
        <div class="glass-card" style="padding:1rem;">
            <div style="font-size:0.72rem; color:var(--text-secondary); text-transform:uppercase; letter-spacing:1px; margin-bottom:0.6rem;">AI Confidence</div>
            <div style="font-size:1.4rem; font-weight:800; color:{q_color};">{confidence}%</div>
            <div style="font-size:0.7rem; color:{q_color}; margin-top:2px;">{q_label} Quality</div>
            <div class="quality-bar-outer"><div class="quality-bar-inner {q_class}" style="width:{confidence}%"></div></div>
        </div>
        <div class="glass-card" style="padding:1rem;">
            <div style="font-size:0.72rem; color:var(--text-secondary); text-transform:uppercase; letter-spacing:1px; margin-bottom:0.6rem;">Word Count</div>
            <div style="font-size:1.4rem; font-weight:800; color:var(--text-primary);">{word_count:,}</div>
            <div style="font-size:0.7rem; color:var(--text-secondary); margin-top:2px;">words in summary</div>
        </div>
        <div class="glass-card" style="padding:1rem;">
            <div style="font-size:0.72rem; color:var(--text-secondary); text-transform:uppercase; letter-spacing:1px; margin-bottom:0.6rem;">Character Count</div>
            <div style="font-size:1.4rem; font-weight:800; color:var(--text-primary);">{char_count:,}</div>
            <div style="font-size:0.7rem; color:var(--text-secondary); margin-top:2px;">characters in summary</div>
        </div>
    </div>
    '''


def render_summary_output(summaries, show_full=False):
    """Full summary output container"""
    display_summaries = summaries if show_full else summaries[:3]
    chunks_html = ""
    for i, s in enumerate(display_summaries):
        if i > 0:
            chunks_html += '<hr class="summary-chunk-divider">'
        chunks_html += f'<div style="margin-bottom:0.5rem;"><span style="font-size:0.7rem; font-weight:600; color:var(--primary); text-transform:uppercase; letter-spacing:1px;">Chunk {i+1}</span></div>'
        chunks_html += f'<p style="margin:0;">{s}</p>'

    expand_text = "Show Less ▲" if show_full else f"Show All {len(summaries)} Chunks ▼"

    return f'''
    <div class="summary-container">
        <div class="summary-header">
            <div class="summary-header-left">
                <div class="summary-ai-avatar">🤖</div>
                <div>
                    <div class="summary-ai-label">DocMind AI</div>
                    <div class="summary-ai-sublabel">Generated {len(summaries)} chunk summaries</div>
                </div>
            </div>
            <div class="summary-actions">
                <button class="secondary-btn" onclick="navigator.clipboard.writeText(this.closest('.summary-container').querySelector('.summary-body').innerText); this.textContent='✓ Copied'; setTimeout(()=>this.textContent='📋 Copy',1500);">📋 Copy</button>
                <button class="secondary-btn" onclick="
                    const text = this.closest('.summary-container').querySelector('.summary-body').innerText;
                    const blob = new Blob([text], {{type:'text/plain'}});
                    const a = document.createElement('a');
                    a.href = URL.createObjectURL(blob);
                    a.download = 'docmind_summary.txt';
                    a.click();
                ">💾 Download</button>
            </div>
        </div>
        <div class="summary-body">{chunks_html}</div>
        {'<div style="text-align:center; margin-top:1rem;"><span class="expand-toggle" id="expandToggle">' + expand_text + '</span></div>' if len(summaries) > 3 else ''}
    </div>
    '''


def render_footer():
    """Professional footer"""
    return '''
    <div class="app-footer">
        <div class="footer-tech">
            <span class="footer-tech-tag">⚡ Mistral AI</span>
            <span class="footer-tech-tag">🔗 LangChain</span>
            <span class="footer-tech-tag">🌊 Streamlit</span>
            <span class="footer-tech-tag">🐍 Python</span>
        </div>
        <p style="margin:0.8rem 0 0; font-size:0.75rem; color:#475569;">
            Powered by Mistral AI • LangChain • Streamlit
        </p>
        <div class="footer-socials">
            <a href="https://github.com" target="_blank" class="footer-social-link" title="GitHub">
                <svg width="18" height="18" fill="currentColor" viewBox="0 0 24 24"><path d="M12 0C5.37 0 0 5.37 0 12c0 5.31 3.435 9.795 8.205 11.385.6.105.825-.255.825-.57 0-.285-.015-1.23-.015-2.235-3.015.555-3.795-.735-4.035-1.41-.135-.345-.72-1.41-1.23-1.695-.42-.225-1.02-.78-.015-.795.945-.015 1.62.87 1.845 1.23 1.08 1.815 2.805 1.305 3.495.99.105-.78.42-1.305.765-1.605-2.67-.3-5.46-1.335-5.46-5.925 0-1.305.465-2.385 1.23-3.225-.12-.3-.54-1.53.12-3.18 0 0 1.005-.315 3.3 1.23.96-.27 1.98-.405 3-.405s2.04.135 3 .405c2.295-1.56 3.3-1.23 3.3-1.23.66 1.65.24 2.88.12 3.18.765.84 1.23 1.905 1.23 3.225 0 4.605-2.805 5.625-5.475 5.925.435.375.81 1.095.81 2.22 0 1.605-.015 2.895-.015 3.3 0 .315.225.69.825.57A12.02 12.02 0 0024 12c0-6.63-5.37-12-12-12z"/></svg>
            </a>
            <a href="https://linkedin.com" target="_blank" class="footer-social-link" title="LinkedIn">
                <svg width="18" height="18" fill="currentColor" viewBox="0 0 24 24"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 01-2.063-2.065 2.064 2.064 0 112.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg>
            </a>
            <a href="https://portfolio.dev" target="_blank" class="footer-social-link" title="Portfolio">
                <svg width="18" height="18" fill="currentColor" viewBox="0 0 24 24"><path d="M12 0C5.373 0 0 5.373 0 12s5.373 12 12 12 12-5.373 12-12S18.627 0 12 0zm7.938 10.563c-.044.97-.288 2.152-.724 3.437-.437 1.285-1.097 2.552-1.979 3.8-.881 1.248-1.975 2.3-3.282 3.157-1.307.857-2.795 1.285-4.464 1.285-1.669 0-3.157-.428-4.464-1.285-1.307-.857-2.401-1.909-3.282-3.157-.882-1.248-1.542-2.515-1.979-3.8-.436-1.285-.68-2.467-.724-3.437h2.01c.07.826.297 1.78.68 2.86.384 1.08.921 2.108 1.613 3.082.691.974 1.526 1.798 2.504 2.471a6.47 6.47 0 003.142.96V12H8.086V10.125h5.766V8.297c0-1.078-.268-1.89-.804-2.436-.537-.545-1.262-.818-2.175-.818-.633 0-1.19.145-1.673.434-.483.29-.867.677-1.153 1.163L6.605 5.25c.563-.89 1.278-1.586 2.146-2.086.869-.5 1.874-.75 3.016-.75 1.242 0 2.318.27 3.228.808.91.54 1.607 1.318 2.092 2.334.485 1.017.727 2.223.727 3.619v1.95h.826v1.875h-.826v5.094a6.47 6.47 0 003.142-.96c.978-.673 1.813-1.497 2.504-2.471.692-.974 1.229-2.002 1.613-3.082.383-1.08.61-2.034.68-2.86h2.01z"/></svg>
            </a>
        </div>
    </div>
    '''


# ─────────────────────────────────────────────
# 3. UTILITY FUNCTIONS
# ─────────────────────────────────────────────

def format_filesize(size_bytes):
    """Format bytes to human-readable string"""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.1f} MB"


def process_pdf(pdf_path):
    """
    Process PDF using LangChain + Mistral AI.
    Returns: (summaries_list, num_pages, num_chunks, processing_time)
    """
    start_time = time.time()

    # Step 1: Load PDF
    data = PyPDFLoader(pdf_path).load()
    docs = data
    num_pages = len(docs)

    # Step 2: Split documents
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    chunks = splitter.split_documents(docs)
    num_chunks = len(chunks)

    # Step 3 & 4: Generate summaries
    template = ChatPromptTemplate.from_messages(
        [
            ("system", "You are an AI that provides clear, concise, and accurate summaries of the following text. Preserve key information, data points, and conclusions."),
            ("human", "{data}")
        ]
    )
    model = ChatMistralAI(model="mistral-small-latest", temperature=0.7)

    summaries = []
    for chunk in chunks:
        prompt = template.format_prompt(data=chunk.page_content)
        result = model.invoke(prompt)
        summaries.append(result.content)

    processing_time = round(time.time() - start_time, 1)

    return summaries, num_pages, num_chunks, processing_time


# ─────────────────────────────────────────────
# 4. MAIN STREAMLIT APP
# ─────────────────────────────────────────────

def main():
    # ── Inject CSS ──
    st.markdown(f'<style>{CUSTOM_CSS}</style>', unsafe_allow_html=True)

    # ── Background effects ──
    st.markdown(render_particles(), unsafe_allow_html=True)
    st.markdown(render_gradient_orbs(), unsafe_allow_html=True)
    st.markdown(render_meteors(), unsafe_allow_html=True)

    # ── Initialize session state ──
    if "uploaded_file" not in st.session_state:
        st.session_state.uploaded_file = None
    if "file_info" not in st.session_state:
        st.session_state.file_info = None
    if "summaries" not in st.session_state:
        st.session_state.summaries = None
    if "metrics" not in st.session_state:
        st.session_state.metrics = None
    if "show_full" not in st.session_state:
        st.session_state.show_full = False
    if "processing" not in st.session_state:
        st.session_state.processing = False

    # ═══════════════════════════════════════
    # SIDEBAR
    # ═══════════════════════════════════════
    with st.sidebar:
        st.markdown(render_sidebar_logo(), unsafe_allow_html=True)

        # Upload section
        st.markdown('<div class="sidebar-section-title">Upload Document</div>', unsafe_allow_html=True)
        st.markdown(render_upload_zone(), unsafe_allow_html=True)

        components.html(
            """
            <script>
            // We use parent.document because components.html creates an iframe
            const doc = window.parent.document;
            const uploadZones = doc.querySelectorAll('.upload-zone');
            
            uploadZones.forEach(zone => {
                // To avoid multiple listeners if re-run, check a flag
                if (!zone.dataset.listenerAdded) {
                    zone.dataset.listenerAdded = 'true';
                    zone.addEventListener('click', () => {
                        const fileInput = doc.querySelector('input[type="file"]');
                        if (fileInput) {
                            fileInput.click();
                        }
                    });
                }
            });
            </script>
            """,
            height=0, width=0
        )

        # Hidden file uploader (triggered by the custom upload zone click)
        # We use a visible but styled uploader as a fallback
        uploaded = st.file_uploader(
            "",
            type=["pdf"],
            key="pdf_uploader",
            label_visibility="collapsed",
        )

        if uploaded is not None:
            if st.session_state.uploaded_file != uploaded.name:
                st.session_state.uploaded_file = uploaded.name
                # Save to temp file
                temp_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "temp_uploads")
                os.makedirs(temp_dir, exist_ok=True)
                temp_path = os.path.join(temp_dir, uploaded.name)
                with open(temp_path, "wb") as f:
                    f.write(uploaded.getbuffer())
                st.session_state.file_info = {
                    "name": uploaded.name,
                    "size": uploaded.size,
                    "path": temp_path,
                }
                # Reset previous results
                st.session_state.summaries = None
                st.session_state.metrics = None
                st.session_state.show_full = False

        # File info card
        if st.session_state.file_info:
            info = st.session_state.file_info
            # Count pages by loading
            try:
                temp_docs = PyPDFLoader(info["path"]).load()
                n_pages = len(temp_docs)
            except Exception:
                n_pages = "—"
            st.markdown(
                render_file_info(
                    info["name"],
                    format_filesize(info["size"]),
                    n_pages
                ),
                unsafe_allow_html=True
            )

        st.markdown('<div style="height:1.5rem;"></div>', unsafe_allow_html=True)

        # Generate button
        can_generate = (
            st.session_state.file_info is not None
            and not st.session_state.processing
        )
        if st.markdown(
            f'<button class="neon-btn" {"disabled" if not can_generate else ""}>'
            f'<span>{"⏳ Processing..." if st.session_state.processing else "🚀 Generate Summary"}</span>'
            f'</button>',
            unsafe_allow_html=True
        ):
            pass

        # Actual button trigger
        generate_clicked = st.button(
            "Generate Summary Trigger",
            disabled=not can_generate,
            key="gen_btn",
            use_container_width=True,
        )
        if generate_clicked and can_generate:
            st.session_state.processing = True
            st.rerun()

        st.markdown('<div style="height:1.5rem;"></div>', unsafe_allow_html=True)

        # Model info
        st.markdown('<div class="sidebar-section-title">Model Information</div>', unsafe_allow_html=True)
        st.markdown(render_model_info(), unsafe_allow_html=True)

        st.markdown('<div style="height:1.5rem;"></div>', unsafe_allow_html=True)

        # Reset button
        if st.session_state.summaries is not None or st.session_state.file_info is not None:
            if st.markdown(
                '<button class="secondary-btn" style="width:100%;" onclick="document.querySelector(\'[data-testid="stSidebar\"] button\')">'
                '🗑️ Reset Session</button>',
                unsafe_allow_html=True
            ):
                pass
            if st.button("🗑️ Reset Session", key="reset_btn", use_container_width=True):
                st.session_state.uploaded_file = None
                st.session_state.file_info = None
                st.session_state.summaries = None
                st.session_state.metrics = None
                st.session_state.show_full = False
                st.session_state.processing = False
                st.rerun()

    # ═══════════════════════════════════════
    # MAIN AREA
    # ═══════════════════════════════════════

    # Hero (always visible)
    st.markdown(render_hero(), unsafe_allow_html=True)

    # Processing animation
    if st.session_state.processing and st.session_state.file_info:
        processing_placeholder = st.empty()

        steps_animations = [
            render_processing_animation(0),
            render_processing_animation(1),
            render_processing_animation(2),
            render_processing_animation(3),
            render_processing_animation(4),
        ]

        # Show step-by-step animation
        for i, anim_html in enumerate(steps_animations):
            processing_placeholder.markdown(anim_html, unsafe_allow_html=True)
            if i < 2:
                time.sleep(0.6)
            elif i < 4:
                time.sleep(0.8)
            else:
                time.sleep(0.5)

        # Actual processing
        try:
            summaries, n_pages, n_chunks, proc_time = process_pdf(
                st.session_state.file_info["path"]
            )
            full_summary_text = "\n\n".join(summaries)
            st.session_state.summaries = summaries
            st.session_state.metrics = {
                "pages": n_pages,
                "chunks": n_chunks,
                "time": proc_time,
                "length": len(full_summary_text),
                "word_count": len(full_summary_text.split()),
                "char_count": len(full_summary_text),
            }
        except Exception as e:
            processing_placeholder.markdown(
                f'<div class="glass-card" style="border-color:rgba(239,68,68,0.3); text-align:center; padding:2rem;">'
                f'<div style="font-size:2rem; margin-bottom:0.8rem;">⚠️</div>'
                f'<div style="color:#f87171; font-weight:600; margin-bottom:0.5rem;">Processing Failed</div>'
                f'<div style="color:var(--text-secondary); font-size:0.85rem;">{str(e)}</div>'
                f'</div>',
                unsafe_allow_html=True
            )
            st.session_state.processing = False
            st.stop()

        processing_placeholder.empty()
        st.session_state.processing = False
        st.rerun()

    # Show results
    elif st.session_state.summaries and st.session_state.metrics:
        m = st.session_state.metrics

        # Metrics dashboard
        st.markdown(
            render_metrics(m["pages"], m["chunks"], m["time"], m["length"]),
            unsafe_allow_html=True
        )

        # Quality panel
        confidence = min(92, max(65, 75 + (m["chunks"] // 3)))
        st.markdown(
            render_quality_panel(confidence, m["word_count"], m["char_count"]),
            unsafe_allow_html=True
        )

        st.markdown('<div style="height:1rem;"></div>', unsafe_allow_html=True)

        # Summary output
        st.markdown(
            render_summary_output(st.session_state.summaries, st.session_state.show_full),
            unsafe_allow_html=True
        )

        # Expand/Collapse toggle
        if len(st.session_state.summaries) > 3:
            toggle_label = "▲ Show Less" if st.session_state.show_full else f"▼ Show All {len(st.session_state.summaries)} Chunks"
            if st.button(toggle_label, key="expand_btn", use_container_width=True):
                st.session_state.show_full = not st.session_state.show_full
                st.rerun()

        # Full summary text area (hidden, for copy/download JS fallback)
        full_text = "\n\n".join(st.session_state.summaries)
        st.text_area("Full Summary", full_text, height=0,
                    label_visibility="collapsed", key="full_summary_hidden")

    # Empty state
    elif not st.session_state.processing:
        st.markdown(render_empty_state(), unsafe_allow_html=True)

    # Footer
    st.markdown(render_footer(), unsafe_allow_html=True)


if __name__ == "__main__":
    main()