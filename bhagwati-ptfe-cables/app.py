#!/usr/bin/env python3
"""
Bhagwati PTFE Cables - All-in-One Standalone Python Web Application
Contains Frontend, Backend Server, API, and Lead Storage in ONE single file.
Zero pip installations required - runs on standard Python standard library.
"""

import http.server
import socketserver
import json
import os
import sys
import webbrowser
import threading
from datetime import datetime

PORT = int(os.environ.get("PORT", 8000))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "enquiries.json")
BACKUP_FILE = os.path.join(BASE_DIR, "enquiries_backup.json")
DATA_LOCK = threading.Lock()

# Embedded Admin Portal HTML
ADMIN_HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Admin Portal | Bhagwati PTFE Cables</title>
  
  <!-- Fonts & Icons -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Mono:ital,wght@0,400;0,500;1,400&family=Manrope:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
  <script src="https://unpkg.com/lucide@latest"></script>

  <style>
    :root {
      --navy: #0d1b2a;
      --ink: #172b3e;
      --steel: #2563a6;
      --steel-hover: #1e528a;
      --mist: #edf3f7;
      --line: #d8e1e8;
      --soft: #f7fafc;
      --border: #e2e8f0;
      --green: #16a34a;
      --red: #dc2626;
      --amber: #d97706;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    body {
      font-family: 'Manrope', -apple-system, sans-serif;
      background: var(--soft);
      color: var(--ink);
      min-height: 100vh;
      display: flex;
      flex-direction: column;
    }

    /* ==================== LOGIN VIEW ==================== */
    #login-view {
      display: flex;
      align-items: center;
      justify-content: center;
      min-height: 100vh;
      padding: 20px;
      background: linear-gradient(135deg, #0d1b2a 0%, #172b3e 100%);
    }

    .login-card {
      background: #ffffff;
      border-radius: 12px;
      max-width: 420px;
      width: 100%;
      padding: 40px 35px;
      box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
      text-align: center;
    }

    .brand-mark {
      width: 48px;
      height: 48px;
      background: var(--navy);
      color: #fff;
      display: grid;
      place-items: center;
      font-family: 'DM Mono', monospace;
      font-size: 24px;
      font-weight: 600;
      border-radius: 8px;
      margin: 0 auto 16px;
    }

    .login-title {
      font-size: 20px;
      font-weight: 800;
      color: var(--navy);
      margin-bottom: 6px;
    }

    .login-subtitle {
      font-size: 13px;
      color: #64748b;
      margin-bottom: 28px;
    }

    .login-form {
      display: grid;
      gap: 18px;
      text-align: left;
    }

    .login-form label {
      display: grid;
      gap: 7px;
      font-size: 12px;
      font-weight: 700;
      color: #475569;
      font-family: 'DM Mono', monospace;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }

    .login-form input {
      padding: 12px 14px;
      border: 1px solid var(--border);
      border-radius: 6px;
      font-size: 14px;
      font-family: 'Manrope', sans-serif;
      outline: 0;
      transition: border-color 0.2s;
    }

    .login-form input:focus {
      border-color: var(--steel);
      box-shadow: 0 0 0 3px rgba(37, 99, 166, 0.12);
    }

    .login-btn {
      background: var(--navy);
      color: #fff;
      border: 0;
      padding: 13px;
      font-size: 14px;
      font-weight: 800;
      border-radius: 6px;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      margin-top: 8px;
      transition: background 0.2s, transform 0.2s;
    }

    .login-btn:hover {
      background: var(--ink);
      transform: translateY(-1px);
    }

    .login-error {
      display: none;
      background: #fef2f2;
      border: 1px solid #fecaca;
      color: #991b1b;
      font-size: 13px;
      padding: 10px 14px;
      border-radius: 6px;
      margin-bottom: 18px;
      text-align: left;
      align-items: center;
      gap: 8px;
    }

    .login-hint {
      margin-top: 22px;
      font-size: 11px;
      color: #94a3b8;
      font-family: 'DM Mono', monospace;
      line-height: 1.5;
    }

    /* ==================== DASHBOARD VIEW ==================== */
    #dashboard-view {
      display: none;
      flex-direction: column;
      flex-grow: 1;
    }

    .top-header {
      background: var(--navy);
      color: #fff;
      padding: 16px 5%;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 15px;
      box-shadow: 0 2px 10px rgba(0, 0, 0, 0.15);
    }

    .header-brand {
      display: flex;
      align-items: center;
      gap: 12px;
      color: #fff;
      text-decoration: none;
      font-weight: 800;
      font-size: 16px;
    }

    .header-actions {
      display: flex;
      gap: 10px;
      align-items: center;
    }

    .nav-btn {
      padding: 8px 14px;
      border-radius: 6px;
      font-size: 12px;
      font-weight: 700;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 7px;
      text-decoration: none;
      border: 1px solid transparent;
      transition: all 0.2s;
    }

    .nav-btn-light {
      background: rgba(255, 255, 255, 0.12);
      color: #fff;
      border-color: rgba(255, 255, 255, 0.2);
    }

    .nav-btn-light:hover {
      background: rgba(255, 255, 255, 0.22);
    }

    .nav-btn-danger {
      background: #dc2626;
      color: #fff;
    }

    .nav-btn-danger:hover {
      background: #b91c1c;
    }

    /* Dashboard Content */
    .dashboard-container {
      padding: 30px 5%;
      flex-grow: 1;
    }

    /* Stats Grid */
    .stats-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 18px;
      margin-bottom: 28px;
    }

    .stat-card {
      background: #fff;
      padding: 22px;
      border-radius: 10px;
      border: 1px solid var(--border);
      box-shadow: 0 1px 3px rgba(0,0,0,0.03);
      display: flex;
      align-items: center;
      justify-content: space-between;
    }

    .stat-info span {
      font-size: 11px;
      font-family: 'DM Mono', monospace;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: #64748b;
    }

    .stat-info h3 {
      font-size: 32px;
      font-weight: 800;
      color: var(--navy);
      margin-top: 4px;
    }

    .stat-icon {
      width: 48px;
      height: 48px;
      border-radius: 10px;
      display: grid;
      place-items: center;
    }

    /* Controls Bar */
    .controls-bar {
      background: #fff;
      padding: 16px 20px;
      border-radius: 8px 8px 0 0;
      border: 1px solid var(--border);
      border-bottom: 0;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 15px;
    }

    .search-box {
      display: flex;
      align-items: center;
      gap: 8px;
      background: var(--soft);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 8px 12px;
      min-width: 260px;
    }

    .search-box input {
      border: 0;
      background: transparent;
      outline: 0;
      font-size: 13px;
      width: 100%;
      font-family: 'Manrope', sans-serif;
    }

    .filter-tabs {
      display: flex;
      gap: 6px;
      align-items: center;
    }

    .filter-tab {
      padding: 6px 12px;
      font-size: 12px;
      font-weight: 700;
      border-radius: 4px;
      cursor: pointer;
      background: transparent;
      border: 1px solid var(--border);
      color: #64748b;
      transition: all 0.2s;
    }

    .filter-tab.active,
    .filter-tab:hover {
      background: var(--navy);
      color: #fff;
      border-color: var(--navy);
    }

    /* Leads Table */
    .table-card {
      background: #fff;
      border-radius: 0 0 8px 8px;
      border: 1px solid var(--border);
      box-shadow: 0 4px 6px -1px rgba(0,0,0,0.03);
      overflow-x: auto;
    }

    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
      text-align: left;
    }

    th {
      background: #f8fafc;
      padding: 14px 18px;
      font-size: 11px;
      font-family: 'DM Mono', monospace;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: #475569;
      border-bottom: 1px solid var(--border);
    }

    td {
      padding: 16px 18px;
      border-bottom: 1px solid var(--border);
      vertical-align: top;
    }

    tr:hover td {
      background: #fafcff;
    }

    .status-badge {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 4px 10px;
      border-radius: 20px;
      font-size: 11px;
      font-weight: 700;
      cursor: pointer;
      border: 1px solid transparent;
      transition: all 0.2s;
    }

    .status-new {
      background: #fef3c7;
      color: #92400e;
      border-color: #fde68a;
    }

    .status-replied {
      background: #dcfce7;
      color: #166534;
      border-color: #bbf7d0;
    }

    .product-tag {
      background: #e0f2fe;
      color: #0369a1;
      padding: 4px 9px;
      border-radius: 4px;
      font-size: 11px;
      font-weight: 700;
      display: inline-block;
    }

    .action-group {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .btn-action {
      padding: 6px 10px;
      font-size: 11px;
      font-weight: 700;
      border-radius: 4px;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      text-decoration: none;
      border: 1px solid var(--border);
      background: #fff;
      color: var(--ink);
      transition: all 0.15s;
      width: max-content;
    }

    .btn-action:hover {
      background: #f1f5f9;
    }

    .btn-whatsapp {
      background: #25d366;
      color: #fff;
      border-color: #22c55e;
    }

    .btn-whatsapp:hover {
      background: #16a34a;
      color: #fff;
    }

    .btn-reply {
      background: var(--navy);
      color: #fff;
      border-color: var(--navy);
    }

    .btn-reply:hover {
      background: var(--ink);
      color: #fff;
    }

    .btn-delete {
      color: #dc2626;
      border-color: #fecaca;
    }

    .btn-delete:hover {
      background: #fee2e2;
    }

    /* Reply Modal */
    .reply-modal {
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(13, 27, 42, 0.75);
      backdrop-filter: blur(4px);
      z-index: 9999;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }

    .reply-modal.open {
      display: flex;
    }

    .reply-box {
      background: #fff;
      border-radius: 10px;
      max-width: 600px;
      width: 100%;
      overflow: hidden;
      box-shadow: 0 25px 50px rgba(0, 0, 0, 0.3);
      animation: pop 0.25s ease;
    }

    .reply-header {
      padding: 16px 22px;
      background: var(--navy);
      color: #fff;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    .reply-body {
      padding: 24px;
      display: grid;
      gap: 16px;
    }

    .reply-body label {
      font-size: 12px;
      font-weight: 700;
      font-family: 'DM Mono', monospace;
      color: #475569;
      display: grid;
      gap: 6px;
    }

    .reply-body input,
    .reply-body textarea {
      padding: 10px 12px;
      border: 1px solid var(--border);
      border-radius: 6px;
      font-size: 13px;
      font-family: 'Manrope', sans-serif;
      outline: 0;
    }

    .reply-body textarea {
      min-height: 120px;
      resize: vertical;
    }

    .reply-footer {
      padding: 14px 24px;
      background: #f8fafc;
      border-top: 1px solid var(--border);
      display: flex;
      justify-content: flex-end;
      gap: 10px;
    }

    @keyframes pop {
      from { transform: scale(0.96); opacity: 0; }
      to { transform: scale(1); opacity: 1; }
    }
  </style>
</head>
<body>

  <!-- ==================== 1. LOGIN SCREEN ==================== -->
  <div id="login-view">
    <div class="login-card">
      <div class="brand-mark">B</div>
      <h2 class="login-title">Admin Portal Login</h2>
      <p class="login-subtitle">Bhagwati PTFE Cables &bull; Leads & Enquiries</p>

      <div class="login-error" id="loginError">
        <i data-lucide="alert-circle" style="width: 16px; height: 16px;"></i>
        <span id="loginErrorText">Incorrect Username or Password</span>
      </div>

      <form class="login-form" id="loginForm">
        <label>
          Username
          <input required type="text" id="username" placeholder="admin" autofocus>
        </label>
        <label>
          Password
          <input required type="password" id="password" placeholder="&bull;&bull;&bull;&bull;&bull;&bull;&bull;&bull;">
        </label>

        <button type="submit" class="login-btn">
          Sign In to Dashboard <i data-lucide="arrow-right" style="width: 16px;"></i>
        </button>
      </form>

      <div class="login-hint">
        Default Access: <strong>admin</strong> / <strong>admin123</strong><br>
        (Can be customized in <code>app.py</code>)
      </div>
    </div>
  </div>

  <!-- ==================== 2. MAIN DASHBOARD ==================== -->
  <div id="dashboard-view">
    <!-- Header -->
    <header class="top-header">
      <a href="/" class="header-brand">
        <div class="brand-mark" style="width:32px; height:32px; font-size:16px; margin:0;">B</div>
        <span>BHAGWATI PTFE CABLES <small style="font-size:10px; font-weight:400; opacity:0.8;">| Admin Portal</small></span>
      </a>

      <div class="header-actions">
        <a href="/" class="nav-btn nav-btn-light" target="_blank">
          <i data-lucide="external-link" style="width: 14px;"></i> View Website
        </a>
        <button onclick="exportToCSV()" class="nav-btn nav-btn-light">
          <i data-lucide="download" style="width: 14px;"></i> Export to CSV
        </button>
        <button onclick="logoutAdmin()" class="nav-btn nav-btn-danger">
          <i data-lucide="log-out" style="width: 14px;"></i> Logout
        </button>
      </div>
    </header>

    <!-- Content -->
    <div class="dashboard-container">
      
      <!-- Stats Row -->
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-info">
            <span>Total Enquiries</span>
            <h3 id="statTotal">0</h3>
          </div>
          <div class="stat-icon" style="background: #e0f2fe; color: #0284c7;">
            <i data-lucide="inbox"></i>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-info">
            <span>New (Pending Reply)</span>
            <h3 id="statNew" style="color: #d97706;">0</h3>
          </div>
          <div class="stat-icon" style="background: #fef3c7; color: #d97706;">
            <i data-lucide="clock"></i>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-info">
            <span>Replied / Completed</span>
            <h3 id="statReplied" style="color: #16a34a;">0</h3>
          </div>
          <div class="stat-icon" style="background: #dcfce7; color: #16a34a;">
            <i data-lucide="check-circle-2"></i>
          </div>
        </div>
      </div>

      <!-- Search & Filters -->
      <div class="controls-bar">
        <div class="search-box">
          <i data-lucide="search" style="width: 15px; color: #94a3b8;"></i>
          <input type="text" id="searchInput" placeholder="Search by name, company, email, phone..." oninput="filterLeads()">
        </div>

        <div class="filter-tabs">
          <button class="filter-tab active" onclick="setFilter('all', this)">All Leads</button>
          <button class="filter-tab" onclick="setFilter('new', this)">New</button>
          <button class="filter-tab" onclick="setFilter('replied', this)">Replied</button>
          <button onclick="loadLeads()" class="nav-btn nav-btn-light" style="color: var(--navy); border-color: var(--border);">
            <i data-lucide="rotate-cw" style="width: 13px;"></i> Refresh
          </button>
        </div>
      </div>

      <!-- Table Card -->
      <div class="table-card">
        <table id="leadsTable">
          <thead>
            <tr>
              <th>Date & Time</th>
              <th>Customer & Company</th>
              <th>Contact Details</th>
              <th>Product Requested</th>
              <th>Customer Message</th>
              <th>Status</th>
              <th>Quick Actions & Reply</th>
            </tr>
          </thead>
          <tbody id="leadsTableBody">
            <!-- Dynamic rows -->
          </tbody>
        </table>

        <!-- Empty state -->
        <div id="emptyState" style="text-align: center; padding: 60px 20px; display: none;">
          <i data-lucide="folder-open" style="width: 44px; height: 44px; color: #94a3b8; margin-bottom: 12px;"></i>
          <h4 style="color: var(--navy); margin-bottom: 6px;">No Customer Leads Found</h4>
          <p style="font-size: 13px; color: #64748b;">Customer inquiries submitted from your website will appear here in real-time.</p>
        </div>
      </div>

    </div>
  </div>

  <!-- ==================== 3. REPLY MODAL ==================== -->
  <div class="reply-modal" id="replyModal">
    <div class="reply-box">
      <div class="reply-header">
        <h4 style="font-size: 15px; font-weight: 700; display: flex; align-items: center; gap: 8px;">
          <i data-lucide="send" style="width: 16px;"></i> Send Reply to Customer
        </h4>
        <button onclick="closeReplyModal()" style="background: none; border: 0; color: #fff; cursor: pointer; font-size: 20px;">&times;</button>
      </div>

      <div class="reply-body">
        <label>
          To (Customer Email)
          <input type="email" id="replyToEmail" readonly>
        </label>
        <label>
          Subject
          <input type="text" id="replySubject" value="Quotation & Information - Bhagwati PTFE Cables">
        </label>
        <label>
          Reply Message
          <textarea id="replyMessageText" placeholder="Type your response or quotation details here..."></textarea>
        </label>
      </div>

      <div class="reply-footer">
        <button onclick="closeReplyModal()" class="btn-action" style="padding: 8px 14px;">Cancel</button>
        <button onclick="sendDirectEmailReply()" class="btn-action btn-reply" style="padding: 8px 16px;">
          <i data-lucide="mail" style="width: 14px;"></i> Open in Email Client
        </button>
      </div>
    </div>
  </div>

  <!-- JavaScript -->
  <script>
    let allLeads = [];
    let currentFilter = 'all';
    let activeReplyIndex = null;

    // Refresh Lucide Icons
    function updateIcons() {
      if (window.lucide) {
        window.lucide.createIcons();
      }
    }

    // Check login state on load
    document.addEventListener('DOMContentLoaded', () => {
      const isAuth = sessionStorage.getItem('bhagwati_admin_auth') === 'true';
      if (isAuth) {
        showDashboard();
      } else {
        showLogin();
      }
    });

    // Login Submission
    document.getElementById('loginForm').addEventListener('submit', (e) => {
      e.preventDefault();
      const u = document.getElementById('username').value.trim();
      const p = document.getElementById('password').value.trim();
      const errEl = document.getElementById('loginError');

      // Default Admin Credentials (can also authenticate with server)
      if (u === 'admin' && p === 'admin123') {
        errEl.style.display = 'none';
        sessionStorage.setItem('bhagwati_admin_auth', 'true');
        showDashboard();
      } else {
        errEl.style.display = 'flex';
        updateIcons();
      }
    });

    function showLogin() {
      document.getElementById('login-view').style.display = 'flex';
      document.getElementById('dashboard-view').style.display = 'none';
      updateIcons();
    }

    function showDashboard() {
      document.getElementById('login-view').style.display = 'none';
      document.getElementById('dashboard-view').style.display = 'flex';
      loadLeads();
    }

    function logoutAdmin() {
      sessionStorage.removeItem('bhagwati_admin_auth');
      showLogin();
    }

    // Load leads from server or localStorage
    async function loadLeads() {
      let leads = [];

      // 1. Try server API
      try {
        const res = await fetch('/api/enquiries');
        if (res.ok) {
          const data = await res.json();
          if (Array.isArray(data)) leads = data;
        }
      } catch (err) {}

      // 2. Merge with localStorage
      const local = JSON.parse(localStorage.getItem('bhagwati_enquiries') || '[]');
      if (leads.length === 0) {
        leads = local;
      } else if (local.length > 0) {
        local.forEach(item => {
          const exists = leads.some(x => x.email === item.email && x.phone === item.phone && x.message === item.message);
          if (!exists) leads.push(item);
        });
      }

      // Default status to 'new' if not present
      leads.forEach(item => {
        if (!item.status) item.status = 'new';
      });

      // Persist merged leads into localStorage so they are never lost
      try {
        localStorage.setItem('bhagwati_enquiries', JSON.stringify(leads));
      } catch (err) {}

      allLeads = leads.slice().reverse();
      renderStats();
      filterLeads();
    }

    function renderStats() {
      const total = allLeads.length;
      const newCount = allLeads.filter(x => x.status === 'new').length;
      const repliedCount = allLeads.filter(x => x.status === 'replied').length;

      document.getElementById('statTotal').textContent = total;
      document.getElementById('statNew').textContent = newCount;
      document.getElementById('statReplied').textContent = repliedCount;
    }

    function setFilter(filter, btn) {
      currentFilter = filter;
      document.querySelectorAll('.filter-tab').forEach(b => b.classList.remove('active'));
      if (btn) btn.classList.add('active');
      filterLeads();
    }

    function filterLeads() {
      const q = document.getElementById('searchInput').value.toLowerCase().trim();
      
      const filtered = allLeads.filter(item => {
        // Filter by tab
        if (currentFilter === 'new' && item.status !== 'new') return false;
        if (currentFilter === 'replied' && item.status !== 'replied') return false;

        // Search text
        if (q) {
          const matchName = (item.name || '').toLowerCase().includes(q);
          const matchCompany = (item.company || '').toLowerCase().includes(q);
          const matchEmail = (item.email || '').toLowerCase().includes(q);
          const matchPhone = (item.phone || '').toLowerCase().includes(q);
          const matchProduct = (item.product || '').toLowerCase().includes(q);
          const matchMsg = (item.message || '').toLowerCase().includes(q);
          return matchName || matchCompany || matchEmail || matchPhone || matchProduct || matchMsg;
        }
        return true;
      });

      renderTable(filtered);
    }

    function renderTable(leads) {
      const tbody = document.getElementById('leadsTableBody');
      const empty = document.getElementById('emptyState');
      const table = document.getElementById('leadsTable');

      if (leads.length === 0) {
        tbody.innerHTML = '';
        table.style.display = 'none';
        empty.style.display = 'block';
        updateIcons();
        return;
      }

      table.style.display = 'table';
      empty.style.display = 'none';
      tbody.innerHTML = '';

      leads.forEach((item, index) => {
        const dateStr = item.server_received_at || item.timestamp || '';
        const formattedDate = dateStr ? new Date(dateStr).toLocaleDateString() + ' ' + new Date(dateStr).toLocaleTimeString([], {hour:'2-digit', minute:'2-digit'}) : 'N/A';
        const cleanPhone = (item.phone || '').replace(/[^0-9]/g, '');
        const isReplied = item.status === 'replied';

        const tr = document.createElement('tr');
        tr.innerHTML = `
          <td style="font-family:'DM Mono', monospace; font-size:11px; color:#64748b; white-space:nowrap;">
            ${formattedDate}
          </td>
          <td>
            <strong style="color:var(--navy); font-size:14px;">${escapeHtml(item.name || 'Unnamed')}</strong>
            <div style="font-size:12px; color:#64748b; margin-top:2px;">${escapeHtml(item.company || 'Direct Client')}</div>
          </td>
          <td>
            <div style="display:flex; flex-direction:column; gap:4px;">
              ${item.phone ? `<a href="tel:${escapeHtml(item.phone)}" style="color:var(--steel); text-decoration:none; font-weight:600;">&#128222; ${escapeHtml(item.phone)}</a>` : ''}
              ${item.email ? `<a href="mailto:${escapeHtml(item.email)}" style="color:#475569; text-decoration:none; font-size:12px;">&#9993; ${escapeHtml(item.email)}</a>` : ''}
            </div>
          </td>
          <td>
            <span class="product-tag">${escapeHtml(item.product || 'General Enquiry')}</span>
          </td>
          <td style="max-width:280px; line-height:1.5; color:#334155; font-size:12px;">
            ${escapeHtml(item.message || '-')}
          </td>
          <td>
            <button onclick="toggleStatus(${index})" class="status-badge ${isReplied ? 'status-replied' : 'status-new'}" title="Click to toggle status">
              <i data-lucide="${isReplied ? 'check' : 'clock'}" style="width:12px; height:12px;"></i>
              ${isReplied ? 'Replied' : 'New'}
            </button>
          </td>
          <td>
            <div class="action-group">
              ${cleanPhone ? `
                <a href="https://wa.me/91${cleanPhone}?text=Hello%20${encodeURIComponent(item.name || '')}%2C%20thank%20you%20for%20contacting%20Bhagwati%20PTFE%20Cables%20regarding%20${encodeURIComponent(item.product || 'wires')}.%20How%20can%20we%20assist%20you%3F" target="_blank" class="btn-action btn-whatsapp" onclick="markAsReplied(${index})">
                  <i data-lucide="message-circle" style="width:13px;"></i> WhatsApp Reply
                </a>
              ` : ''}
              ${item.email ? `
                <button onclick="openReplyModal(${index})" class="btn-action btn-reply">
                  <i data-lucide="mail" style="width:13px;"></i> Email Reply
                </button>
              ` : ''}
              <button onclick="deleteLead(${index})" class="btn-action btn-delete">
                <i data-lucide="trash-2" style="width:12px;"></i> Delete
              </button>
            </div>
          </td>
        `;
        tbody.appendChild(tr);
      });

      updateIcons();
    }

    function toggleStatus(index) {
      if (allLeads[index]) {
        allLeads[index].status = allLeads[index].status === 'replied' ? 'new' : 'replied';
        saveLeadsToStorage();
        renderStats();
        filterLeads();
      }
    }

    function markAsReplied(index) {
      if (allLeads[index]) {
        allLeads[index].status = 'replied';
        saveLeadsToStorage();
        renderStats();
        filterLeads();
      }
    }

    function deleteLead(index) {
      if (confirm('Are you sure you want to delete this enquiry?')) {
        allLeads.splice(index, 1);
        saveLeadsToStorage();
        renderStats();
        filterLeads();
      }
    }

    function saveLeadsToStorage() {
      localStorage.setItem('bhagwati_enquiries', JSON.stringify(allLeads.slice().reverse()));
    }

    // Reply Modal
    function openReplyModal(index) {
      activeReplyIndex = index;
      const lead = allLeads[index];
      if (!lead) return;

      document.getElementById('replyToEmail').value = lead.email || '';
      document.getElementById('replySubject').value = `Quotation regarding ${lead.product || 'PTFE Cables'} - Bhagwati PTFE Cables`;
      document.getElementById('replyMessageText').value = `Dear ${lead.name || 'Sir/Madam'},\\n\\nThank you for reaching out to Bhagwati PTFE Cables regarding ${lead.product || 'our cable solutions'}.\\n\\nIn response to your requirement:\\n"${lead.message || ''}"\\n\\nPlease find our details below...\\n\\nBest Regards,\\nBhagwati PTFE Cables\\nMeerut, UP, India\\nPhone: +91 8619245453\\nEmail: bhagwatiptfecables@gmail.com`;

      document.getElementById('replyModal').classList.add('open');
      updateIcons();
    }

    function closeReplyModal() {
      document.getElementById('replyModal').classList.remove('open');
      activeReplyIndex = null;
    }

    function sendDirectEmailReply() {
      const email = document.getElementById('replyToEmail').value;
      const subject = encodeURIComponent(document.getElementById('replySubject').value);
      const body = encodeURIComponent(document.getElementById('replyMessageText').value);

      if (activeReplyIndex !== null) {
        markAsReplied(activeReplyIndex);
      }

      window.location.href = `mailto:${email}?subject=${subject}&body=${body}`;
      closeReplyModal();
    }

    // Export Leads to CSV
    function exportToCSV() {
      if (!allLeads.length) {
        alert('No enquiries to export.');
        return;
      }

      const headers = ['Date', 'Name', 'Company', 'Email', 'Phone', 'Product', 'Message', 'Status'];
      const rows = allLeads.map(e => [
        `"${(e.server_received_at || e.timestamp || '').replace(/"/g, '""')}"`,
        `"${(e.name || '').replace(/"/g, '""')}"`,
        `"${(e.company || '').replace(/"/g, '""')}"`,
        `"${(e.email || '').replace(/"/g, '""')}"`,
        `"${(e.phone || '').replace(/"/g, '""')}"`,
        `"${(e.product || '').replace(/"/g, '""')}"`,
        `"${(e.message || '').replace(/"/g, '""')}"`,
        `"${(e.status || 'new').replace(/"/g, '""')}"`
      ]);

      const csvContent = 'data:text/csv;charset=utf-8,' + [headers.join(','), ...rows.map(r => r.join(','))].join('\\n');
      const encodedUri = encodeURI(csvContent);
      const link = document.createElement('a');
      link.setAttribute('href', encodedUri);
      link.setAttribute('download', `bhagwati_leads_${new Date().toISOString().slice(0,10)}.csv`);
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    }

    function escapeHtml(str) {
      return String(str).replace(/[&<>"']/g, function(m) {
        return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m];
      });
    }

    // Close on escape key
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') closeReplyModal();
    });
  </script>
</body>
</html>
"""


# Complete embedded HTML/CSS/JS frontend
HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Bhagwati PTFE Cables | Precision Engineering. Reliable Connectivity.</title>
  <meta name="description" content="Industrial manufacturing partner delivering dependable, high-temperature PTFE wire and cable solutions engineered for critical applications.">
  
  <!-- Fonts -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Mono:ital,wght@0,300;0,400;0,500;1,400&family=Manrope:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
  
  <!-- Lucide Icons -->
  <script src="https://unpkg.com/lucide@latest"></script>

  <!-- Complete Bundled Stylesheet -->
  <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Mono:ital,wght@0,300;0,400;0,500;1,400&family=Manrope:wght@300;400;500;600;700;800&display=swap');

    :root {
      --navy: #0d1b2a;
      --ink: #172b3e;
      --steel: #2563a6;
      --steel-hover: #1e528a;
      --mist: #edf3f7;
      --line: #d8e1e8;
      --soft: #f7fafc;
      --accent-blue: #91bedc;
      --light-blue: #e8f2f8;
      --border: #e2e8f0;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    html {
      scroll-behavior: smooth;
    }

    body {
      color: var(--ink);
      background: var(--soft);
      font-family: 'Manrope', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      -webkit-font-smoothing: antialiased;
    }

    .site-shell {
      overflow-x: hidden;
      position: relative;
    }

    /* ==================== NAVIGATION ==================== */
    .nav {
      height: 78px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 5.5%;
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      z-index: 100;
      color: #fff;
      border-bottom: 1px solid rgba(255, 255, 255, 0.18);
      transition: background-color 0.3s ease, border-color 0.3s ease;
    }

    .nav.scrolled {
      position: fixed;
      background: rgba(13, 27, 42, 0.96);
      backdrop-filter: blur(10px);
      border-bottom: 1px solid rgba(255, 255, 255, 0.1);
      box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 11px;
      color: inherit;
      text-decoration: none;
      font-weight: 800;
      font-size: 14px;
      letter-spacing: 0.08em;
    }

    .brand b {
      display: block;
      font-size: 8px;
      letter-spacing: 0.22em;
      color: #a8c8e2;
      margin-top: 3px;
      font-weight: 600;
    }

    .brand-mark {
      display: grid;
      place-items: center;
      width: 34px;
      height: 34px;
      border: 1px solid #8ab4d4;
      font-family: "DM Mono", monospace;
      font-size: 19px;
      font-weight: 400;
      color: #fff;
    }

    .brand-logo-img {
      width: 38px;
      height: 38px;
      object-fit: contain;
      border-radius: 6px;
      background: #ffffff;
      padding: 2px;
      border: 1px solid #8ab4d4;
      flex-shrink: 0;
    }

    .nav-links {
      display: flex;
      align-items: center;
      gap: 29px;
    }

    .nav-links a,
    .footer-links a,
    .footer-links button {
      border: 0;
      background: none;
      color: inherit;
      font: inherit;
      cursor: pointer;
      text-decoration: none;
      transition: color 0.25s ease;
    }

    .nav-links a {
      font-size: 12px;
      font-weight: 600;
      color: #dce7ef;
    }

    .nav-links a:hover {
      color: #ffffff;
    }

    .quote-button,
    .primary-button {
      background: #e8f2f8 !important;
      color: var(--navy) !important;
      padding: 13px 18px;
      border: 0;
      display: inline-flex;
      align-items: center;
      gap: 10px;
      font-weight: 800 !important;
      font-size: 13px;
      cursor: pointer;
      text-decoration: none;
      transition: transform 0.25s ease, background 0.25s ease, color 0.25s ease;
    }

    .quote-button:hover,
    .primary-button:hover {
      transform: translateY(-2px);
      background: #ffffff !important;
    }

    .menu-button {
      display: none;
      background: none;
      border: 0;
      color: white;
      cursor: pointer;
      padding: 8px;
    }

    /* ==================== HERO SECTION ==================== */
    .hero {
      min-height: 740px;
      background-image: url('https://images.unsplash.com/photo-1717386255773-1e3037c81788?crop=entropy&cs=srgb&fm=jpg&q=85');
      background-size: cover;
      background-position: center;
      position: relative;
      color: #fff;
      display: flex;
      align-items: center;
      padding: 140px 11% 90px;
    }

    .hero-overlay {
      position: absolute;
      inset: 0;
      background: linear-gradient(90deg, rgba(8, 24, 39, 0.94) 0%, rgba(8, 24, 39, 0.72) 55%, rgba(8, 24, 39, 0.25) 100%);
    }

    .hero-content {
      position: relative;
      max-width: 790px;
      animation: rise 0.8s ease both;
      z-index: 2;
    }

    .eyebrow,
    .section-label {
      font: 11px "DM Mono", monospace;
      letter-spacing: 0.15em;
      color: #5c87ad;
      display: flex;
      align-items: center;
      gap: 14px;
      text-transform: uppercase;
    }

    .eyebrow span,
    .section-label i {
      width: 38px;
      height: 1px;
      background: #73a7ce;
      display: inline-block;
    }

    .eyebrow.light {
      color: #aac9df;
    }

    .hero h1 {
      font-size: clamp(43px, 6vw, 83px);
      line-height: 1.03;
      letter-spacing: -0.065em;
      margin: 23px 0 25px;
      font-weight: 700;
    }

    .hero h1 em,
    h2 em {
      font-style: normal;
      color: #91bedc;
    }

    .hero-subtitle {
      font-size: 17px;
      line-height: 1.7;
      color: #d2e0e9;
      max-width: 490px;
    }

    .hero-actions {
      display: flex;
      gap: 14px;
      margin-top: 38px;
    }

    .ghost-button {
      background: transparent;
      border: 1px solid rgba(255, 255, 255, 0.5);
      color: #fff;
      padding: 13px 19px;
      display: inline-flex;
      gap: 10px;
      align-items: center;
      font-weight: 700;
      font-size: 13px;
      cursor: pointer;
      text-decoration: none;
      transition: all 0.25s ease;
    }

    .ghost-button:hover {
      background: rgba(255, 255, 255, 0.12);
      border-color: #fff;
    }

    .hero-note {
      position: absolute;
      right: 11%;
      bottom: 65px;
      display: flex;
      gap: 15px;
      align-items: flex-start;
      border-left: 1px solid rgba(255, 255, 255, 0.45);
      padding-left: 15px;
      z-index: 2;
    }

    .hero-note span {
      font: 13px "DM Mono", monospace;
      color: #a4cae4;
    }

    .hero-note b,
    .hero-note small {
      display: block;
    }

    .hero-note b {
      font-size: 11px;
      letter-spacing: 0.05em;
      color: #fff;
    }

    .hero-note small {
      font-size: 10px;
      color: #b7cbd7;
      margin-top: 5px;
    }

    /* ==================== TRUST STRIP ==================== */
    .trust-strip {
      display: flex;
      justify-content: space-around;
      background: #dfeaf1;
      color: #416079;
      padding: 18px 9%;
      font: 10px "DM Mono", monospace;
      letter-spacing: 0.12em;
      text-transform: uppercase;
    }

    /* ==================== COMMON SECTION STYLES ==================== */
    .section {
      padding: 120px 10.5%;
    }

    .section-label {
      margin-bottom: 52px;
    }

    .about {
      background: #f8fbfd;
    }

    .about-grid,
    .section-heading,
    .contact-grid {
      display: grid;
      grid-template-columns: 1.12fr 0.88fr;
      gap: 12%;
    }

    .about h2,
    .section-heading h2,
    .contact h2,
    .why h2,
    .quality-section h2 {
      font-size: clamp(32px, 4.2vw, 59px);
      line-height: 1.1;
      letter-spacing: -0.06em;
      margin: 0;
      font-weight: 700;
    }

    .about-copy {
      font-size: 14px;
      line-height: 1.9;
      color: #617284;
    }

    .about-copy .lead {
      font-size: 18px;
      line-height: 1.65;
      color: var(--ink);
      margin-top: 0;
      margin-bottom: 16px;
      font-weight: 500;
    }

    .text-button {
      border: 0;
      background: none;
      color: var(--steel);
      font-weight: 800;
      font-size: 14px;
      display: inline-flex;
      gap: 8px;
      align-items: center;
      padding: 22px 0;
      cursor: pointer;
      text-decoration: none;
      transition: gap 0.2s ease, color 0.2s ease;
    }

    .text-button:hover {
      gap: 12px;
      color: var(--navy);
    }

    .values {
      display: grid;
      grid-template-columns: 1.6fr 1fr;
      margin-top: 75px;
      min-height: 220px;
    }

    .value-image img {
      height: 100%;
      width: 100%;
      object-fit: cover;
      display: block;
    }

    .value-card {
      background: var(--navy);
      color: #fff;
      padding: 40px;
      display: flex;
      flex-direction: column;
      justify-content: center;
    }

    .value-card > span {
      font: 10px "DM Mono", monospace;
      letter-spacing: 0.16em;
      color: #a8c6dc;
    }

    .value-list {
      display: grid;
      gap: 17px;
      margin-top: 24px;
    }

    .value-list b {
      display: flex;
      align-items: center;
      gap: 9px;
      font-size: 14px;
      font-weight: 600;
    }

    .value-list svg {
      width: 15px;
      height: 15px;
      color: #79b1d5;
    }

    /* ==================== PRODUCTS ==================== */
    .products {
      background: #ffffff;
    }

    .section-heading {
      align-items: end;
      margin-bottom: 53px;
    }

    .section-heading p {
      font-size: 14px;
      line-height: 1.8;
      color: #647689;
      margin: 0;
      max-width: 360px;
    }

    .product-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 20px;
    }

    .product-card {
      border: 1px solid var(--line);
      background: #fff;
      transition: transform 0.3s ease, box-shadow 0.3s ease;
      display: flex;
      flex-direction: column;
    }

    .product-card:hover {
      transform: translateY(-5px);
      box-shadow: 0 15px 30px rgba(13, 27, 42, 0.1);
    }

    .product-image {
      height: 205px;
      position: relative;
      overflow: hidden;
    }

    .product-image img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      filter: saturate(0.72);
      transition: transform 0.4s ease;
    }

    .product-card:hover img {
      transform: scale(1.05);
    }

    .product-image:after {
      content: "";
      position: absolute;
      inset: 0;
      background: linear-gradient(0deg, rgba(13, 27, 42, 0.5), transparent 55%);
    }

    .product-image span {
      position: absolute;
      z-index: 1;
      bottom: 13px;
      left: 17px;
      color: #fff;
      font: 11px "DM Mono", monospace;
      font-weight: 500;
    }

    .product-info {
      padding: 22px 20px 20px;
      display: flex;
      flex-direction: column;
      flex-grow: 1;
    }

    .product-info h3 {
      font-size: 16px;
      margin: 0 0 10px;
      font-weight: 700;
      color: var(--ink);
    }

    .product-info p {
      font-size: 12px;
      line-height: 1.6;
      color: #708092;
      min-height: 40px;
      margin-bottom: 15px;
    }

    .product-info button {
      border: 0;
      background: none;
      color: var(--steel);
      font-weight: 800;
      font-size: 12px;
      padding: 8px 0;
      display: flex;
      gap: 8px;
      align-items: center;
      cursor: pointer;
      margin-top: auto;
      transition: gap 0.2s ease, color 0.2s ease;
    }

    .product-info button:hover {
      gap: 12px;
      color: var(--navy);
    }

    /* ==================== QUALITY ASSURANCE ==================== */
    .quality-section {
      display: grid;
      grid-template-columns: 1fr 0.82fr;
      background: var(--navy);
      color: #fff;
    }

    .quality-content {
      padding: 105px 10%;
    }

    .section-label.light {
      color: #9bbbd2;
    }

    .quality-section h2 {
      margin-bottom: 25px;
    }

    .quality-content > p {
      color: #b6cad8;
      font-size: 14px;
      line-height: 1.8;
      max-width: 520px;
    }

    .quality-image img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      display: block;
      opacity: 0.83;
    }

    .quality-points {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 20px;
      margin-top: 55px;
    }

    .quality-points div {
      border-top: 1px solid rgba(255, 255, 255, 0.22);
      padding-top: 17px;
    }

    .quality-points svg {
      color: #83b9da;
      width: 23px;
      height: 23px;
      margin-bottom: 20px;
    }

    .quality-points b,
    .quality-points span {
      display: block;
    }

    .quality-points b {
      font-size: 12px;
      font-weight: 700;
      color: #fff;
    }

    .quality-points span {
      font-size: 10px;
      line-height: 1.6;
      color: #a9bfce;
      margin-top: 7px;
    }

    /* ==================== INFRASTRUCTURE ==================== */
    .infrastructure {
      background: #eef4f7;
    }

    .gallery {
      height: 410px;
      display: grid;
      grid-template-columns: 1.45fr 0.8fr;
      grid-template-rows: 1fr 1fr;
      gap: 13px;
      position: relative;
    }

    .gallery img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }

    .gallery img:first-child {
      grid-row: span 2;
    }

    .gallery-caption {
      position: absolute;
      bottom: 20px;
      left: 20px;
      background: rgba(13, 27, 42, 0.93);
      color: #fff;
      padding: 20px 24px;
      display: grid;
      grid-template-columns: 30px 1fr;
      align-items: center;
      column-gap: 10px;
      box-shadow: 0 10px 25px rgba(0, 0, 0, 0.25);
    }

    .gallery-caption svg {
      grid-row: span 2;
      color: #8fbfdd;
      width: 24px;
      height: 24px;
    }

    .gallery-caption b {
      font-size: 12px;
      color: #fff;
    }

    .gallery-caption span {
      font: 9px "DM Mono", monospace;
      color: #b4cedd;
      margin-top: 4px;
    }

    /* ==================== WHY BHAGWATI ==================== */
    .why {
      background: #dce9f0;
      padding: 110px 10.5%;
    }

    .why .section-label {
      margin-bottom: 35px;
    }

    .why h2 {
      margin-bottom: 50px;
    }

    .why-grid {
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      border-top: 1px solid #a8becb;
    }

    .why-grid div {
      padding: 20px 15px 20px 0;
      border-right: 1px solid #a8becb;
      display: flex;
      flex-direction: column;
      gap: 25px;
      min-height: 128px;
      transition: background-color 0.2s ease;
    }

    .why-grid div:not(:first-child) {
      padding-left: 15px;
    }

    .why-grid span {
      font: 11px "DM Mono", monospace;
      color: #6286a0;
    }

    .why-grid b {
      font-size: 13px;
      line-height: 1.4;
      font-weight: 700;
      color: var(--ink);
    }

    .why-grid svg {
      margin-top: auto;
      color: #2563a6;
      width: 17px;
      height: 17px;
    }

    /* ==================== CONTACT ==================== */
    .contact {
      background: #fff;
    }

    .contact-grid {
      gap: 15%;
    }

    .contact h2 {
      margin-bottom: 25px;
    }

    .contact-grid > div > p {
      color: #6c7d8c;
      font-size: 14px;
      line-height: 1.8;
      max-width: 400px;
    }

    .contact-details {
      display: grid;
      gap: 15px;
      margin-top: 35px;
      color: #425d72;
      font-size: 13px;
    }

    .contact-details a,
    .contact-details span {
      display: flex;
      gap: 11px;
      align-items: center;
      color: inherit;
      text-decoration: none;
      transition: color 0.2s ease;
    }

    .contact-details a:hover {
      color: var(--steel);
    }

    .contact-details svg {
      width: 16px;
      height: 16px;
      color: var(--steel);
      flex-shrink: 0;
    }

    .whatsapp-quick-btn {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: #25d366;
      color: #fff !important;
      font-weight: 700;
      font-size: 12px;
      padding: 10px 16px;
      margin-top: 15px;
      border-radius: 4px;
      text-decoration: none;
      width: max-content;
      transition: transform 0.2s ease, opacity 0.2s ease;
    }

    .whatsapp-quick-btn:hover {
      transform: translateY(-2px);
      opacity: 0.95;
    }

    .whatsapp-float {
      position: fixed;
      right: 22px;
      bottom: 22px;
      z-index: 999;
      display: inline-flex;
      align-items: center;
      gap: 9px;
      background: #25d366;
      color: #ffffff !important;
      font-family: "Manrope", sans-serif;
      font-weight: 700;
      font-size: 13px;
      padding: 12px 18px;
      border-radius: 999px;
      text-decoration: none;
      box-shadow: 0 10px 25px rgba(37, 211, 102, 0.38);
      transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    .whatsapp-float:hover {
      transform: translateY(-3px);
      box-shadow: 0 14px 30px rgba(37, 211, 102, 0.48);
    }

    .form-actions-row {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      align-items: center;
    }

    .whatsapp-form-btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      background: #25d366;
      color: #ffffff;
      border: 0;
      padding: 14px 22px;
      font: 700 13px "Manrope", sans-serif;
      border-radius: 4px;
      cursor: pointer;
      transition: background 0.2s ease, transform 0.2s ease;
    }

    .whatsapp-form-btn:hover {
      background: #1ebe5d;
      transform: translateY(-1px);
    }

    .map-embed-wrap {
      margin-top: 24px;
      border: 1px solid #d8e1e8;
      border-radius: 8px;
      overflow: hidden;
      background: #f7fafc;
      box-shadow: 0 4px 14px rgba(13, 27, 42, 0.06);
    }

    .map-embed-wrap iframe {
      display: block;
      width: 100%;
      height: 220px;
      border: 0;
    }

    .map-embed-footer {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 10px 14px;
      background: #edf3f7;
      font-size: 12px;
      color: #425d72;
    }

    .map-embed-footer a {
      color: var(--steel);
      font-weight: 700;
      text-decoration: none;
      display: inline-flex;
      align-items: center;
      gap: 5px;
    }

    .map-embed-footer a:hover {
      text-decoration: underline;
    }

    .enquiry-form {
      display: grid;
      gap: 19px;
    }

    .form-row {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 15px;
    }

    .enquiry-form label {
      font: 10px "DM Mono", monospace;
      letter-spacing: 0.08em;
      color: #597185;
      text-transform: uppercase;
      display: grid;
      gap: 8px;
    }

    .enquiry-form input,
    .enquiry-form select,
    .enquiry-form textarea {
      width: 100%;
      border: 0;
      border-bottom: 1px solid #c9d6df;
      padding: 10px 0;
      background: transparent;
      color: var(--ink);
      font: 13px 'Manrope', sans-serif;
      outline: 0;
      transition: border-color 0.2s ease;
    }

    .enquiry-form input:focus,
    .enquiry-form select:focus,
    .enquiry-form textarea:focus {
      border-color: var(--steel);
    }

    .enquiry-form textarea {
      min-height: 70px;
      resize: vertical;
    }

    .form-submit {
      background: var(--navy) !important;
      color: #fff !important;
      width: max-content;
      margin-top: 5px;
      border: 0;
    }

    .form-submit:disabled {
      opacity: 0.6;
      cursor: wait;
    }

    .form-message {
      font-size: 12px;
      padding: 12px 15px;
      display: none;
      gap: 9px;
      align-items: center;
      border-radius: 2px;
    }

    .form-message.visible {
      display: flex;
    }

    .success {
      color: #2d6a4f;
      background: #e7f5ed;
    }

    .error {
      color: #a54444;
      background: #faeded;
    }

    /* ==================== FOOTER ==================== */
    .footer {
      background: var(--navy);
      color: #fff;
      padding: 65px 10.5% 23px;
    }

    .footer-brand p {
      color: #9eb4c4;
      font-size: 12px;
      margin-top: 20px;
      max-width: 320px;
      line-height: 1.6;
    }

    .footer-links {
      display: flex;
      justify-content: flex-end;
      gap: 115px;
      margin-top: -35px;
    }

    .footer-links > div {
      display: grid;
      gap: 10px;
      align-content: start;
    }

    .footer-links b {
      font: 10px "DM Mono", monospace;
      color: #79aac9;
      letter-spacing: 0.15em;
      text-transform: uppercase;
      margin-bottom: 6px;
    }

    .footer-links span,
    .footer-links a,
    .footer-links button {
      color: #adbfcc;
      font-size: 11px;
      text-align: left;
      text-decoration: none;
    }

    .footer-links a:hover,
    .footer-links button:hover {
      color: #ffffff;
    }

    .footer-bottom {
      border-top: 1px solid rgba(255, 255, 255, 0.15);
      margin-top: 62px;
      padding-top: 18px;
      display: flex;
      justify-content: space-between;
      color: #8098a9;
      font: 9px "DM Mono", monospace;
    }

    /* ==================== BUILT-IN ADMIN MODAL ==================== */
    .admin-modal-overlay {
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(13, 27, 42, 0.75);
      backdrop-filter: blur(5px);
      z-index: 9999;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }

    .admin-modal-overlay.open {
      display: flex;
    }

    .admin-modal-box {
      background: #ffffff;
      border-radius: 8px;
      max-width: 950px;
      width: 100%;
      max-height: 90vh;
      display: flex;
      flex-direction: column;
      box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.35);
      overflow: hidden;
      animation: rise 0.3s ease both;
    }

    .admin-modal-header {
      padding: 18px 24px;
      background: var(--navy);
      color: #fff;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    .admin-modal-header h3 {
      font-size: 16px;
      font-weight: 700;
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .admin-modal-close {
      background: none;
      border: 0;
      color: #cbd5e1;
      cursor: pointer;
      font-size: 20px;
      padding: 4px;
      display: flex;
    }

    .admin-modal-close:hover {
      color: #fff;
    }

    .admin-modal-toolbar {
      padding: 14px 24px;
      background: #f8fafc;
      border-bottom: 1px solid var(--border);
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
    }

    .admin-modal-body {
      padding: 20px 24px;
      overflow-y: auto;
      flex-grow: 1;
    }

    .admin-table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
    }

    .admin-table th {
      background: #f1f5f9;
      padding: 12px 14px;
      font-size: 11px;
      font-family: 'DM Mono', monospace;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: #475569;
      border-bottom: 1px solid var(--border);
      text-align: left;
    }

    .admin-table td {
      padding: 14px;
      border-bottom: 1px solid var(--border);
      vertical-align: top;
    }

    .admin-table tr:hover td {
      background: #f8fafc;
    }

    .admin-btn {
      padding: 7px 12px;
      font-size: 12px;
      font-weight: 700;
      border-radius: 4px;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      text-decoration: none;
      border: 1px solid transparent;
      transition: all 0.2s ease;
    }

    .admin-btn-primary {
      background: var(--navy);
      color: #fff;
    }

    .admin-btn-outline {
      background: #fff;
      color: var(--ink);
      border-color: var(--border);
    }

    .admin-btn-outline:hover {
      background: #f1f5f9;
    }

    .admin-badge {
      display: inline-block;
      padding: 3px 8px;
      background: #e0f2fe;
      color: #0369a1;
      font-size: 11px;
      font-weight: 700;
      border-radius: 4px;
    }

    .whatsapp-badge {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      color: #16a34a;
      font-weight: 700;
      text-decoration: none;
      font-size: 11px;
      background: #dcfce7;
      padding: 3px 8px;
      border-radius: 4px;
      margin-top: 4px;
      width: max-content;
    }

    @keyframes rise {
      from {
        opacity: 0;
        transform: translateY(18px);
      }
      to {
        opacity: 1;
        transform: translateY(0);
      }
    }

    /* ==================== RESPONSIVE STYLES ==================== */
    @media (max-width: 900px) {
      .nav-links {
        gap: 18px;
      }
      .product-grid {
        grid-template-columns: repeat(2, 1fr);
      }
      .why-grid {
        grid-template-columns: repeat(3, 1fr);
      }
      .footer-links {
        gap: 40px;
      }
    }

    @media (max-width: 800px) {
      .nav {
        height: 68px;
        padding: 0 6%;
      }
      .menu-button {
        display: block;
      }
      .nav-links {
        display: none;
        position: absolute;
        top: 68px;
        left: 0;
        right: 0;
        background: var(--navy);
        padding: 24px 6%;
        flex-direction: column;
        align-items: flex-start;
        gap: 19px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
      }
      .nav-links.open {
        display: flex;
      }
      .hero {
        min-height: 680px;
        padding: 110px 7% 70px;
      }
      .hero h1 {
        font-size: 47px;
      }
      .hero-note {
        right: 7%;
        bottom: 28px;
      }
      .trust-strip {
        gap: 16px;
        overflow-x: auto;
        justify-content: flex-start;
        white-space: nowrap;
        padding: 16px 7%;
        font-size: 8px;
      }
      .section {
        padding: 78px 7%;
      }
      .about-grid,
      .section-heading,
      .contact-grid {
        grid-template-columns: 1fr;
        gap: 30px;
      }
      .values {
        grid-template-columns: 1fr;
        margin-top: 45px;
      }
      .value-image {
        height: 230px;
      }
      .product-grid {
        grid-template-columns: 1fr 1fr;
      }
      .quality-section {
        grid-template-columns: 1fr;
      }
      .quality-content {
        padding: 75px 7%;
      }
      .quality-image {
        height: 300px;
      }
      .quality-points {
        gap: 12px;
      }
      .gallery {
        height: 350px;
      }
      .why {
        padding: 75px 7%;
      }
      .why-grid {
        grid-template-columns: 1fr 1fr;
      }
      .why-grid div {
        border-bottom: 1px solid #a8becb;
      }
      .why-grid div:nth-child(odd) {
        padding-left: 0;
      }
      .why-grid div:nth-child(even) {
        padding-left: 15px;
      }
      .footer {
        padding: 55px 7% 20px;
      }
      .footer-links {
        justify-content: flex-start;
        gap: 50px;
        margin-top: 45px;
        flex-wrap: wrap;
      }
      .footer-bottom {
        gap: 15px;
        flex-direction: column;
      }
      .form-row {
        grid-template-columns: 1fr;
      }
    }

    @media (max-width: 480px) {
      .hero h1 {
        font-size: 38px;
      }
      .hero-actions {
        flex-direction: column;
        align-items: stretch;
      }
      .hero-actions .primary-button,
      .hero-actions .ghost-button {
        justify-content: center;
      }
      .hero-note {
        display: none;
      }
      .product-grid {
        grid-template-columns: 1fr;
      }
      .why-grid {
        grid-template-columns: 1fr;
      }
      .why-grid div {
        border-right: none;
        padding-left: 0 !important;
      }
      .quality-points {
        grid-template-columns: 1fr;
      }
      .quality-points div {
        display: grid;
        grid-template-columns: 30px 1fr;
        column-gap: 10px;
      }
      .quality-points svg {
        grid-row: span 2;
        margin: 0;
      }
      .quality-points span {
        grid-column: 2;
      }
      .gallery {
        grid-template-columns: 1fr;
        height: 450px;
      }
      .gallery img:first-child {
        grid-row: span 1;
      }
      .gallery img:nth-child(2) {
        display: none;
      }
    }
  </style>
</head>
<body>

  <div class="site-shell">

    <!-- ==================== HEADER & NAVIGATION ==================== -->
    <header class="nav" id="main-nav">
      <a href="#home" class="brand" data-testid="brand-logo">
        <img src="images/logo.jpeg" alt="Bhagwati PTFE Cables Logo" class="brand-logo-img">
        <span>BHAGWATI <b>PTFE CABLES</b></span>
      </a>

      <button class="menu-button" id="menu-toggle" aria-label="Toggle navigation" data-testid="mobile-menu-button">
        <i data-lucide="menu" id="menu-icon"></i>
      </button>

      <nav class="nav-links" id="nav-links">
        <a href="#about" data-testid="nav-about">About Us</a>
        <a href="#products" data-testid="nav-products">Products</a>
        <a href="#quality" data-testid="nav-quality">Quality</a>
        <a href="#infrastructure" data-testid="nav-infrastructure">Infrastructure</a>
        <a href="#contact" data-testid="nav-contact">Contact Us</a>
        <a href="#contact" class="quote-button" data-testid="nav-quote">
          Get a Quote <i data-lucide="arrow-right" style="width: 15px; height: 15px;"></i>
        </a>
        <a href="/admin" id="admin-nav-link" title="Admin Login - View Customer Enquiries" style="background:transparent; color:rgba(255,255,255,0.65); padding:7px 13px; border-radius:5px; font-size:12px; font-weight:600; display:inline-flex; align-items:center; gap:5px; text-decoration:none; border:1px solid rgba(255,255,255,0.2); transition:all 0.2s; font-family:'DM Mono', monospace; letter-spacing:0.03em;" onmouseover="this.style.color='#fff';this.style.borderColor='rgba(255,255,255,0.5)'" onmouseout="this.style.color='rgba(255,255,255,0.65)';this.style.borderColor='rgba(255,255,255,0.2)'">
          &#128274; Admin
        </a>
      </nav>
    </header>

    <main>
      <!-- ==================== HERO SECTION ==================== -->
      <section id="home" class="hero">
        <div class="hero-overlay"></div>
        <div class="hero-content">
          <p class="eyebrow light" data-testid="hero-eyebrow">
            ENGINEERED FOR CONFIDENCE <span></span>
          </p>
          <h1 data-testid="hero-heading">
            Precision Engineering.<br>
            <em>Reliable Connectivity.</em>
          </h1>
          <p class="hero-subtitle" data-testid="hero-subheading">
            Delivering quality and reliability through advanced PTFE cable solutions.
          </p>
          <div class="hero-actions">
            <a href="#products" class="primary-button" data-testid="hero-explore-button">
              Explore Products <i data-lucide="arrow-right" style="width: 17px; height: 17px;"></i>
            </a>
            <a href="#contact" class="ghost-button" data-testid="hero-contact-button">
              Contact Us <i data-lucide="move-up-right" style="width: 16px; height: 16px;"></i>
            </a>
          </div>
        </div>

        <div class="hero-note" data-testid="hero-note">
          <span>01</span>
          <div>
            <b>Built for the critical path</b>
            <small>Reliable cable solutions for modern industry</small>
          </div>
        </div>
      </section>

      <!-- ==================== TRUST STRIP ==================== -->
      <section class="trust-strip" data-testid="trust-strip">
        <span>Precision-led manufacturing</span>
        <span>Thoughtful engineering</span>
        <span>Responsive partnership</span>
      </section>

      <!-- ==================== 01 / ABOUT US ==================== -->
      <section id="about" class="section about">
        <div class="section-label">
          <span>01 / ABOUT US</span>
          <i></i>
        </div>

        <div class="about-grid">
          <div>
            <h2 data-testid="about-heading">
              The connection between <em>performance</em> and possibility.
            </h2>
          </div>
          <div class="about-copy">
            <p class="lead" data-testid="about-introduction">
              Bhagwati PTFE Cables is an industrial manufacturing partner focused on dependable cable solutions for businesses that cannot compromise on performance.
            </p>
            <p>
              We combine a quality-first mindset with responsive service to help our customers move from requirement to reliable result. Our approach is precise, practical and built for long-term relationships.
            </p>
            <a href="#contact" class="text-button" data-testid="about-contact-button">
              Start a conversation <i data-lucide="chevron-right" style="width: 16px; height: 16px;"></i>
            </a>
          </div>
        </div>

        <div class="values">
          <div class="value-image">
            <img src="images/factory.jpg" onerror="this.onerror=null; this.src='https://images.pexels.com/photos/14804699/pexels-photo-14804699.jpeg?auto=compress&cs=tinysrgb&h=650&w=940';" alt="Industrial manufacturing facility" data-testid="about-image">
          </div>
          <div class="value-card">
            <span>OUR VALUES</span>
            <div class="value-list">
              <b><i data-lucide="check"></i> Quality</b>
              <b><i data-lucide="check"></i> Honesty</b>
              <b><i data-lucide="check"></i> Innovation</b>
              <b><i data-lucide="check"></i> Customer Satisfaction</b>
            </div>
          </div>
        </div>
      </section>

      <!-- ==================== 02 / PRODUCTS ==================== -->
      <section id="products" class="section products">
        <div class="section-label">
          <span>02 / PRODUCTS</span>
          <i></i>
        </div>

        <div class="section-heading">
          <div>
            <h2 data-testid="products-heading">
              Solutions that keep<br>
              <em>industry moving.</em>
            </h2>
          </div>
          <p>
            Explore our core product categories. Detailed technical information can be tailored to your approved requirements.
          </p>
        </div>

        <div class="product-grid">
          <!-- Product Card 1 -->
          <article class="product-card" data-testid="product-card-0">
            <div class="product-image">
              <img src="images/teflon%20wire.jpeg" onerror="this.onerror=null; this.src='https://images.pexels.com/photos/28286031/pexels-photo-28286031.jpeg?auto=compress&cs=tinysrgb&h=650&w=940';" alt="Teflon (PTFE) Wire">
              <span>01</span>
            </div>
            <div class="product-info">
              <h3>Teflon (PTFE) Wire</h3>
              <p>High-performance PTFE insulated wires engineered for extreme temperatures (-65°C to +260°C), superior dielectric strength, and chemical resistance.</p>
              <button onclick="selectProductAndScroll('Teflon (PTFE) Wire')" data-testid="product-enquiry-0">
                Enquire <i data-lucide="arrow-right" style="width: 15px; height: 15px;"></i>
              </button>
            </div>
          </article>

          <!-- Product Card 2 -->
          <article class="product-card" data-testid="product-card-1">
            <div class="product-image">
              <img src="images/FG%20brided.jpeg" onerror="this.onerror=null; this.src='https://images.pexels.com/photos/30367510/pexels-photo-30367510.jpeg?auto=compress&cs=tinysrgb&h=650&w=940';" alt="FG Braided Wire">
              <span>02</span>
            </div>
            <div class="product-info">
              <h3>FG Braided Wire</h3>
              <p>Heavy-duty fiberglass braided high-temperature wires offering exceptional thermal protection, abrasion resistance, and mechanical durability for furnaces and industrial machinery.</p>
              <button onclick="selectProductAndScroll('FG Braided Wire')" data-testid="product-enquiry-1">
                Enquire <i data-lucide="arrow-right" style="width: 15px; height: 15px;"></i>
              </button>
            </div>
          </article>

          <!-- Product Card 3 -->
          <article class="product-card" data-testid="product-card-2">
            <div class="product-image">
              <img src="images/NPC%20Brided.jpeg" onerror="this.onerror=null; this.src='https://images.unsplash.com/photo-1496247749665-49cf5b1022e9?crop=entropy&cs=srgb&fm=jpg&q=85';" alt="NPC Braided Wire">
              <span>03</span>
            </div>
            <div class="product-info">
              <h3>NPC Braided Wire</h3>
              <p>Nickel-plated copper braided wires built for superior corrosion resistance, reliable conductivity, and continuous operation in harsh thermal environments.</p>
              <button onclick="selectProductAndScroll('NPC Braided Wire')" data-testid="product-enquiry-2">
                Enquire <i data-lucide="arrow-right" style="width: 15px; height: 15px;"></i>
              </button>
            </div>
          </article>

          <!-- Product Card 4 -->
          <article class="product-card" data-testid="product-card-3">
            <div class="product-image">
              <img src="images/product-industrial-cables.jpg" onerror="this.onerror=null; this.src='https://images.pexels.com/photos/14804699/pexels-photo-14804699.jpeg?auto=compress&cs=tinysrgb&h=650&w=940';" alt="Industrial Cables">
              <span>04</span>
            </div>
            <div class="product-info">
              <h3>Industrial Cables</h3>
              <p>Dependable connectivity for equipment, systems and production lines.</p>
              <button onclick="selectProductAndScroll('Industrial Cables')" data-testid="product-enquiry-3">
                Enquire <i data-lucide="arrow-right" style="width: 15px; height: 15px;"></i>
              </button>
            </div>
          </article>

          <!-- Product Card 5 -->
          <article class="product-card" data-testid="product-card-4">
            <div class="product-image">
              <img src="images/product-custom-cables.jpg" onerror="this.onerror=null; this.src='https://images.pexels.com/photos/28286031/pexels-photo-28286031.jpeg?auto=compress&cs=tinysrgb&h=650&w=940';" alt="Custom Cable Solutions">
              <span>05</span>
            </div>
            <div class="product-info">
              <h3>Custom Cable Solutions</h3>
              <p>A considered approach to your specific cable requirements.</p>
              <button onclick="selectProductAndScroll('Custom Cable Solutions')" data-testid="product-enquiry-4">
                Enquire <i data-lucide="arrow-right" style="width: 15px; height: 15px;"></i>
              </button>
            </div>
          </article>
        </div>
      </section>

      <!-- ==================== 03 / QUALITY ASSURANCE ==================== -->
      <section id="quality" class="quality-section">
        <div class="quality-content">
          <div class="section-label light">
            <span>03 / QUALITY ASSURANCE</span>
            <i></i>
          </div>

          <h2 data-testid="quality-heading">
            Precision is not a promise.<br>
            <em>It is our process.</em>
          </h2>
          <p>
            From careful material handling to product inspection, every stage is approached with discipline and attention to detail. We build reliability into the work, not just the final result.
          </p>

          <div class="quality-points">
            <div>
              <i data-lucide="shield-check"></i>
              <b>Quality control</b>
              <span>Clear, considered checks throughout production.</span>
            </div>
            <div>
              <i data-lucide="flask-conical"></i>
              <b>Product inspection</b>
              <span>Focused review before solutions leave our care.</span>
            </div>
            <div>
              <i data-lucide="gauge"></i>
              <b>Consistent performance</b>
              <span>Dependability designed into every requirement.</span>
            </div>
          </div>
        </div>

        <div class="quality-image">
          <img src="images/machinery.jpg" onerror="this.onerror=null; this.src='https://images.unsplash.com/photo-1496247749665-49cf5b1022e9?crop=entropy&cs=srgb&fm=jpg&q=85';" alt="Manufacturing machinery">
        </div>
      </section>

      <!-- ==================== 04 / INFRASTRUCTURE ==================== -->
      <section id="infrastructure" class="section infrastructure">
        <div class="section-label">
          <span>04 / INFRASTRUCTURE</span>
          <i></i>
        </div>

        <div class="section-heading">
          <div>
            <h2 data-testid="infrastructure-heading">
              Capability you can<br>
              <em>see in action.</em>
            </h2>
          </div>
          <p>
            Our visual story is rooted in organized production, practical machinery and a hands-on understanding of industrial requirements.
          </p>
        </div>

        <div class="gallery">
          <img src="images/infrastructure-reels.jpg" onerror="this.onerror=null; this.src='https://images.pexels.com/photos/30367510/pexels-photo-30367510.jpeg?auto=compress&cs=tinysrgb&h=650&w=940';" alt="Cable reels in production" data-testid="infrastructure-image-1">
          <img src="images/infrastructure-wires.jpg" onerror="this.onerror=null; this.src='https://images.pexels.com/photos/28286031/pexels-photo-28286031.jpeg?auto=compress&cs=tinysrgb&h=650&w=940';" alt="Copper wires and cables" data-testid="infrastructure-image-2">
          
          <div class="gallery-caption">
            <i data-lucide="factory"></i>
            <b>Made with intent</b>
            <span>Production &bull; Inspection &bull; Partnership</span>
          </div>
        </div>
      </section>

      <!-- ==================== 05 / WHY BHAGWATI ==================== -->
      <section class="why">
        <div class="section-label light">
          <span>05 / WHY BHAGWATI</span>
          <i></i>
        </div>

        <h2>
          Strong foundations.<br>
          <em>Clear advantages.</em>
        </h2>

        <div class="why-grid">
          <div data-testid="why-item-0">
            <span>01</span>
            <b>Focus on Quality</b>
            <i data-lucide="arrow-right"></i>
          </div>
          <div data-testid="why-item-1">
            <span>02</span>
            <b>Reliable Products</b>
            <i data-lucide="arrow-right"></i>
          </div>
          <div data-testid="why-item-2">
            <span>03</span>
            <b>Customer-Oriented Approach</b>
            <i data-lucide="arrow-right"></i>
          </div>
          <div data-testid="why-item-3">
            <span>04</span>
            <b>Consistent Performance</b>
            <i data-lucide="arrow-right"></i>
          </div>
          <div data-testid="why-item-4">
            <span>05</span>
            <b>Customized Solutions</b>
            <i data-lucide="arrow-right"></i>
          </div>
        </div>
      </section>

      <!-- ==================== 06 / CONTACT US ==================== -->
      <section id="contact" class="contact section">
        <div class="section-label">
          <span>06 / CONTACT US</span>
          <i></i>
        </div>

        <div class="contact-grid">
          <div>
            <h2 data-testid="contact-heading">
              Let's build the<br>
              <em>right connection.</em>
            </h2>
            <p>
              Tell us what you are working on. We'll review your requirement and get back to you with a considered response.
            </p>

            <div class="contact-details">
              <span>
                <i data-lucide="mail"></i> 
                <a href="mailto:bhagwatiptfecables@gmail.com">bhagwatiptfecables@gmail.com</a>
              </span>
              <span>
                <i data-lucide="phone"></i> 
                <a href="tel:8619245453">+91 8619245453</a>
              </span>
              <span>
                <i data-lucide="map-pin"></i> 
                <a href="https://www.google.com/maps/search/?api=1&query=WJ5W%2BXP%20Meerut%2C%20Uttar%20Pradesh" target="_blank" rel="noopener noreferrer" title="Open in Google Maps">
                  Krishna Colony Partapur, Meerut (WJ5W+XP)
                </a>
              </span>

              <!-- WhatsApp Quick Contact Enhancement -->
              <a href="https://wa.me/918619245453?text=Hello%2C%20I%20would%20like%20to%20enquire%20about%20Bhagwati%20PTFE%20Cables." target="_blank" rel="noopener noreferrer" class="whatsapp-quick-btn">
                <i data-lucide="message-square" style="width: 15px; height: 15px;"></i> Chat on WhatsApp
              </a>
            </div>

            <!-- Google Maps Location Embed -->
            <div class="map-embed-wrap" data-testid="company-google-map">
              <iframe
                src="https://maps.google.com/maps?q=WJ5W%2BXP%20Meerut%2C%20Uttar%20Pradesh&t=&z=16&ie=UTF8&iwloc=&output=embed"
                loading="lazy"
                referrerpolicy="no-referrer-when-downgrade"
                title="Bhagwati PTFE Cables Location - WJ5W+XP Meerut, Uttar Pradesh">
              </iframe>
              <div class="map-embed-footer">
                <span>WJ5W+XP Meerut, Uttar Pradesh</span>
                <a href="https://www.google.com/maps/search/?api=1&query=WJ5W%2BXP%20Meerut%2C%20Uttar%20Pradesh" target="_blank" rel="noopener noreferrer">
                  Get Directions <i data-lucide="external-link" style="width: 13px; height: 13px;"></i>
                </a>
              </div>
            </div>
          </div>

          <!-- Interactive Enquiry Form -->
          <form id="enquiryForm" class="enquiry-form" data-testid="enquiry-form">
            <div class="form-row">
              <label>
                Name
                <input required name="name" id="form-name" placeholder="Your name" data-testid="enquiry-name">
              </label>
              <label>
                Company Name
                <input required name="company" id="form-company" placeholder="Company name" data-testid="enquiry-company">
              </label>
            </div>

            <div class="form-row">
              <label>
                Email
                <input required type="email" name="email" id="form-email" placeholder="you@company.com" data-testid="enquiry-email">
              </label>
              <label>
                Phone Number
                <input required type="tel" name="phone" id="form-phone" placeholder="Phone number" data-testid="enquiry-phone">
              </label>
            </div>

            <label>
              Product Requirement
              <select required name="product" id="form-product" data-testid="enquiry-product">
                <option value="">Select a category</option>
                <option value="Teflon (PTFE) Wire">Teflon (PTFE) Wire</option>
                <option value="FG Braided Wire">FG Braided Wire</option>
                <option value="NPC Braided Wire">NPC Braided Wire</option>
                <option value="Industrial Cables">Industrial Cables</option>
                <option value="Custom Cable Solutions">Custom Cable Solutions</option>
              </select>
            </label>

            <label>
              Message
              <textarea required minlength="10" name="message" id="form-message" placeholder="Tell us a little about your requirement" data-testid="enquiry-message"></textarea>
            </label>

            <div class="form-actions-row">
              <button class="primary-button form-submit" type="submit" id="submitBtn" data-testid="enquiry-submit">
                <span id="submitText">Send Enquiry</span>
                <i data-lucide="arrow-right" style="width: 17px; height: 17px;"></i>
              </button>
              <button type="button" class="whatsapp-form-btn" onclick="sendEnquiryViaWhatsApp()" data-testid="enquiry-whatsapp">
                <i data-lucide="message-circle" style="width: 17px; height: 17px;"></i>
                Send on WhatsApp
              </button>
            </div>

            <div class="form-message success" id="successMessage" data-testid="enquiry-success">
              <i data-lucide="check" style="width: 17px; height: 17px;"></i> Thank you &mdash; your enquiry has been recorded.
            </div>
            <div class="form-message error" id="errorMessage" data-testid="enquiry-error">
              <i data-lucide="alert-circle" style="width: 17px; height: 17px;"></i> We couldn't save your enquiry. Please try again.
            </div>
          </form>
        </div>
      </section>
    </main>

    <!-- ==================== FOOTER ==================== -->
    <footer class="footer">
      <div class="footer-brand">
        <a href="#home" class="brand" data-testid="footer-brand">
          <img src="images/logo.jpeg" alt="Bhagwati PTFE Cables Logo" class="brand-logo-img">
          <span>BHAGWATI <b>PTFE CABLES</b></span>
        </a>
        <p>
          Specialist manufacturer of PTFE wires, cables, and bespoke high-temperature solutions for engineering excellence.
        </p>
      </div>

      <div class="footer-links">
        <div>
          <b>Navigation</b>
          <a href="#about">About Us</a>
          <a href="#products">Products</a>
          <a href="#quality">Quality Assurance</a>
          <a href="#infrastructure">Infrastructure</a>
          <a href="#contact">Contact</a>
        </div>
        <div>
          <b>Products</b>
          <a href="#products" onclick="selectProductAndScroll('Teflon (PTFE) Wire')">Teflon (PTFE) Wire</a>
          <a href="#products" onclick="selectProductAndScroll('FG Braided Wire')">FG Braided Wire</a>
          <a href="#products" onclick="selectProductAndScroll('NPC Braided Wire')">NPC Braided Wire</a>
          <a href="#products" onclick="selectProductAndScroll('Industrial Cables')">Industrial Cables</a>
          <a href="#products" onclick="selectProductAndScroll('Custom Cable Solutions')">Custom Solutions</a>
        </div>
        <div>
          <b>Contact</b>
          <span>Meerut, UP, India</span>
          <a href="tel:8619245453">+91 8619245453</a>
          <a href="mailto:bhagwatiptfecables@gmail.com">bhagwatiptfecables@gmail.com</a>
        </div>
      </div>

      <div class="footer-bottom">
        <span>&copy; <span id="current-year"></span> Bhagwati PTFE Cables. All rights reserved.</span>
        <span>
          <button onclick="openAdminModal()" style="background:none; border:none; color: #79aac9; cursor:pointer; font-weight: 600; font-size: inherit; font-family: inherit;">
            &#128203; View Enquiries (Admin)
          </button>
          &nbsp;&bull;&nbsp; Engineered with Precision
        </span>
      </div>
    </footer>

  </div>

  <!-- ==================== BUILT-IN ENQUIRIES ADMIN MODAL ==================== -->
  <div class="admin-modal-overlay" id="adminModal">
    <div class="admin-modal-box">
      <div class="admin-modal-header">
        <h3><i data-lucide="clipboard-list" style="width: 18px;"></i> Customer Enquiries Portal</h3>
        <button class="admin-modal-close" onclick="closeAdminModal()">&times;</button>
      </div>

      <div class="admin-modal-toolbar">
        <div>
          <span style="font-size: 12px; font-weight: 700; color: var(--navy);">Total Leads: <span id="modalTotalCount">0</span></span>
        </div>
        <div style="display: flex; gap: 8px;">
          <button onclick="exportModalToCSV()" class="admin-btn admin-btn-outline">
            <i data-lucide="download" style="width: 14px;"></i> Export to CSV / Excel
          </button>
          <button onclick="loadModalEnquiries()" class="admin-btn admin-btn-primary">
            <i data-lucide="rotate-cw" style="width: 14px;"></i> Refresh
          </button>
          <button onclick="clearAllEnquiries()" class="admin-btn admin-btn-outline" style="color: #dc2626;">
            <i data-lucide="trash-2" style="width: 14px;"></i> Clear All
          </button>
        </div>
      </div>

      <div class="admin-modal-body">
        <table class="admin-table" id="modalTable">
          <thead>
            <tr>
              <th>Date & Time</th>
              <th>Contact Details</th>
              <th>Product</th>
              <th>Message</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody id="modalEnquiryRows">
            <!-- Dynamic rows -->
          </tbody>
        </table>
        <div id="modalEmptyState" style="text-align: center; padding: 50px 20px; color: #64748b; display: none;">
          <i data-lucide="inbox" style="width: 40px; height: 40px; margin-bottom: 10px; color: #94a3b8;"></i>
          <h4 style="color: var(--navy); margin-bottom: 5px;">No Enquiries Yet</h4>
          <p style="font-size: 13px;">Customer enquiries submitted through the form will appear here automatically.</p>
        </div>
      </div>
    </div>
  </div>

  <!-- Complete Bundled Logic -->
  <script>
    // Initialize Lucide Icons
    function refreshIcons() {
      if (window.lucide) {
        window.lucide.createIcons();
      }
    }

    document.addEventListener('DOMContentLoaded', () => {
      refreshIcons();

      // Dynamic Year in footer
      const yearEl = document.getElementById('current-year');
      if (yearEl) {
        yearEl.textContent = new Date().getFullYear();
      }

      // Mobile Menu Toggle
      const menuBtn = document.getElementById('menu-toggle');
      const navLinks = document.getElementById('nav-links');
      let menuOpen = false;

      if (menuBtn && navLinks) {
        menuBtn.addEventListener('click', () => {
          menuOpen = !menuOpen;
          navLinks.classList.toggle('open', menuOpen);
          menuBtn.innerHTML = menuOpen
            ? '<i data-lucide="x"></i>'
            : '<i data-lucide="menu"></i>';
          refreshIcons();
        });

        // Close menu when clicking any nav link
        navLinks.querySelectorAll('a').forEach(link => {
          link.addEventListener('click', () => {
            if (menuOpen) {
              menuOpen = false;
              navLinks.classList.remove('open');
              menuBtn.innerHTML = '<i data-lucide="menu"></i>';
              refreshIcons();
            }
          });
        });
      }

      // Navbar scroll background change
      const nav = document.getElementById('main-nav');
      window.addEventListener('scroll', () => {
        if (window.scrollY > 50) {
          nav.classList.add('scrolled');
        } else {
          nav.classList.remove('scrolled');
        }
      });

      // Contact / Enquiry Form Submission
      const form = document.getElementById('enquiryForm');
      const submitBtn = document.getElementById('submitBtn');
      const submitText = document.getElementById('submitText');
      const successMsg = document.getElementById('successMessage');
      const errorMsg = document.getElementById('errorMessage');

      if (form) {
        form.addEventListener('submit', async (e) => {
          e.preventDefault();

          // UI status: sending
          submitBtn.disabled = true;
          submitText.textContent = 'Sending...';
          successMsg.classList.remove('visible');
          errorMsg.classList.remove('visible');

          const formData = {
            name: document.getElementById('form-name').value.trim(),
            company: document.getElementById('form-company').value.trim(),
            email: document.getElementById('form-email').value.trim(),
            phone: document.getElementById('form-phone').value.trim(),
            product: document.getElementById('form-product').value,
            message: document.getElementById('form-message').value.trim(),
            timestamp: new Date().toISOString()
          };

          try {
            // 1. Try sending to backend API if available
            try {
              await fetch('/api/enquiries', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(formData)
              });
            } catch (err) {
              // Ignore network error if hosted on static host
            }

            // 2. Always persist into browser's localStorage
            const saved = JSON.parse(localStorage.getItem('bhagwati_enquiries') || '[]');
            saved.push(formData);
            localStorage.setItem('bhagwati_enquiries', JSON.stringify(saved));

            // Success feedback
            successMsg.classList.add('visible');
            form.reset();
            refreshIcons();
          } catch (err) {
            console.error('Submission error:', err);
            errorMsg.classList.add('visible');
            refreshIcons();
          } finally {
            submitBtn.disabled = false;
            submitText.textContent = 'Send Enquiry';
          }
        });
      }
    });

    // Helper: Select product in form and smooth scroll to contact section
    function selectProductAndScroll(productName) {
      const productSelect = document.getElementById('form-product');
      const contactSection = document.getElementById('contact');

      if (productSelect) {
        productSelect.value = productName;
        productSelect.style.borderColor = 'var(--steel)';
        setTimeout(() => {
          productSelect.style.borderColor = '';
        }, 2000);
      }

      if (contactSection) {
        contactSection.scrollIntoView({ behavior: 'smooth' });
      }
    }

    // ==================== ADMIN MODAL LOGIC ====================
    let modalEnquiriesList = [];

    function openAdminModal() {
      document.getElementById('adminModal').classList.add('open');
      loadModalEnquiries();
    }

    function closeAdminModal() {
      document.getElementById('adminModal').classList.remove('open');
    }

    async function loadModalEnquiries() {
      const rowsEl = document.getElementById('modalEnquiryRows');
      const emptyStateEl = document.getElementById('modalEmptyState');
      const tableEl = document.getElementById('modalTable');
      const countEl = document.getElementById('modalTotalCount');

      let list = [];

      // Try server first
      try {
        const res = await fetch('/api/enquiries');
        if (res.ok) {
          const data = await res.json();
          if (Array.isArray(data)) list = data;
        }
      } catch (e) {}

      // Merge with localStorage
      const local = JSON.parse(localStorage.getItem('bhagwati_enquiries') || '[]');
      if (list.length === 0) {
        list = local;
      } else if (local.length > 0) {
        local.forEach(item => {
          const exists = list.some(x => x.email === item.email && x.phone === item.phone && x.message === item.message);
          if (!exists) list.push(item);
        });
      }

      modalEnquiriesList = list.slice().reverse();
      countEl.textContent = modalEnquiriesList.length;

      if (modalEnquiriesList.length === 0) {
        tableEl.style.display = 'none';
        emptyStateEl.style.display = 'block';
      } else {
        tableEl.style.display = 'table';
        emptyStateEl.style.display = 'none';
        rowsEl.innerHTML = '';

        modalEnquiriesList.forEach(item => {
          const dateStr = item.server_received_at || item.timestamp || '';
          const formattedDate = dateStr ? new Date(dateStr).toLocaleString() : 'N/A';
          const phoneClean = (item.phone || '').replace(/[^0-9]/g, '');

          const tr = document.createElement('tr');
          tr.innerHTML = `
            <td style="font-family:'DM Mono', monospace; font-size:11px; color:#64748b; white-space:nowrap;">
              ${formattedDate}
            </td>
            <td>
              <strong style="color:var(--navy); font-size:14px;">${escapeHtml(item.name || 'Unnamed')}</strong>
              <div style="font-size:12px; color:#64748b; margin:2px 0 6px;">${escapeHtml(item.company || 'Individual')}</div>
              <div style="display:flex; flex-direction:column; gap:3px; font-size:12px;">
                ${item.email ? `<a href="mailto:${escapeHtml(item.email)}" style="color:var(--steel); text-decoration:none;">&#9993; ${escapeHtml(item.email)}</a>` : ''}
                ${item.phone ? `<a href="tel:${escapeHtml(item.phone)}" style="color:var(--steel); text-decoration:none;">&#128222; ${escapeHtml(item.phone)}</a>` : ''}
              </div>
            </td>
            <td>
              <span class="admin-badge">${escapeHtml(item.product || 'General')}</span>
            </td>
            <td style="max-width:280px; line-height:1.5; color:#334155; font-size:12px;">
              ${escapeHtml(item.message || '-')}
            </td>
            <td>
              <div style="display:flex; flex-direction:column; gap:5px;">
                ${phoneClean ? `
                  <a href="https://wa.me/91${phoneClean}?text=Hello%20${encodeURIComponent(item.name || '')}%2C%20thank%20you%20for%20contacting%20Bhagwati%20PTFE%20Cables." target="_blank" class="whatsapp-badge">
                    Chat on WhatsApp
                  </a>
                ` : ''}
                ${item.email ? `
                  <a href="mailto:${escapeHtml(item.email)}?subject=Quotation%20-%20Bhagwati%20PTFE%20Cables" class="admin-btn admin-btn-outline" style="padding:3px 8px; font-size:11px;">
                    Reply Email
                  </a>
                ` : ''}
              </div>
            </td>
          `;
          rowsEl.appendChild(tr);
        });
      }
      refreshIcons();
    }

    function exportModalToCSV() {
      if (!modalEnquiriesList.length) {
        alert('No enquiries to export.');
        return;
      }
      const headers = ['Date', 'Name', 'Company', 'Email', 'Phone', 'Product', 'Message'];
      const rows = modalEnquiriesList.map(e => [
        `"${(e.server_received_at || e.timestamp || '').replace(/"/g, '""')}"`,
        `"${(e.name || '').replace(/"/g, '""')}"`,
        `"${(e.company || '').replace(/"/g, '""')}"`,
        `"${(e.email || '').replace(/"/g, '""')}"`,
        `"${(e.phone || '').replace(/"/g, '""')}"`,
        `"${(e.product || '').replace(/"/g, '""')}"`,
        `"${(e.message || '').replace(/"/g, '""')}"`
      ]);
      const csvContent = 'data:text/csv;charset=utf-8,' + [headers.join(','), ...rows.map(r => r.join(','))].join('\n');
      const encodedUri = encodeURI(csvContent);
      const link = document.createElement('a');
      link.setAttribute('href', encodedUri);
      link.setAttribute('download', `bhagwati_leads_${new Date().toISOString().slice(0,10)}.csv`);
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    }

    function clearAllEnquiries() {
      if (confirm('Are you sure you want to clear all stored enquiries from browser memory?')) {
        localStorage.removeItem('bhagwati_enquiries');
        loadModalEnquiries();
      }
    }

    function escapeHtml(str) {
      return String(str).replace(/[&<>"']/g, function(m) {
        return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m];
      });
    }

    // Send Enquiry directly via WhatsApp
    function sendEnquiryViaWhatsApp() {
      const name = (document.getElementById('form-name')?.value || '').trim();
      const company = (document.getElementById('form-company')?.value || '').trim();
      const email = (document.getElementById('form-email')?.value || '').trim();
      const phone = (document.getElementById('form-phone')?.value || '').trim();
      const product = (document.getElementById('form-product')?.value || '').trim();
      const message = (document.getElementById('form-message')?.value || '').trim();

      let text = "Hello Bhagwati PTFE Cables, I would like to enquire:";
      if (name) text += "\nName: " + name;
      if (company) text += "\nCompany: " + company;
      if (phone) text += "\nPhone: " + phone;
      if (email) text += "\nEmail: " + email;
      if (product) text += "\nProduct: " + product;
      if (message) text += "\nRequirement: " + message;

      const waUrl = "https://wa.me/918619245453?text=" + encodeURIComponent(text);
      window.open(waUrl, "_blank", "noopener,noreferrer");
    }

    // Close modal on escape key
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') closeAdminModal();
    });
  </script>

  <!-- Floating WhatsApp Chat Button -->
  <a href="https://wa.me/918619245453?text=Hello%20Bhagwati%20PTFE%20Cables%2C%20I%20would%20like%20to%20enquire%20about%20your%20wires%20and%20cables." target="_blank" rel="noopener noreferrer" class="whatsapp-float" title="Chat with us on WhatsApp" data-testid="floating-whatsapp">
    <svg viewBox="0 0 32 32" width="20" height="20" fill="currentColor" aria-hidden="true">
      <path d="M16.004 2.667C8.64 2.667 2.667 8.64 2.667 16c0 2.353.616 4.65 1.787 6.675L2.667 29.333l6.835-1.792A13.28 13.28 0 0 0 16.004 29.333c7.363 0 13.333-5.97 13.333-13.333S23.367 2.667 16.004 2.667zm7.775 18.87c-.328.923-1.91 1.766-2.64 1.876-.683.103-1.547.147-2.495-.155-.575-.183-1.313-.427-2.257-.836-3.971-1.716-6.564-5.736-6.762-6.002-.198-.266-1.613-2.147-1.613-4.095s1.02-2.905 1.382-3.301c.362-.396.79-.495 1.053-.495.264 0 .527.003.758.014.243.012.569-.092.89.68.328.79 1.118 2.737 1.217 2.936.098.198.164.43.033.696-.132.266-.198.43-.396.66-.198.23-.417.515-.595.692-.198.198-.404.413-.173.81.23.396 1.024 1.69 2.2 2.737 1.512 1.347 2.787 1.765 3.183 1.963.396.198.627.165.858-.1.23-.265.989-1.153 1.252-1.55.264-.396.527-.33.89-.198.362.132 2.307 1.088 2.703 1.286.396.198.66.297.758.462.098.165.098.957-.23 1.88z"/>
    </svg>
    <span>WhatsApp Us</span>
  </a>
</body>
</html>
"""

class BhagwatiAppHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def do_GET(self):
        # Serve main website
        if self.path in ("/", "/index.html", "/home"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_CONTENT.encode("utf-8"))
            return

        # Serve admin portal (embedded)
        if self.path in ("/admin", "/admin.html", "/admin/"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(ADMIN_HTML_CONTENT.encode("utf-8"))
            return

        # API: Return all enquiries (no caching so admin always sees latest leads)
        if self.path == "/api/enquiries":
            enquiries = self.load_enquiries()
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
            self.send_header("Pragma", "no-cache")
            self.end_headers()
            self.wfile.write(json.dumps(enquiries, indent=2, ensure_ascii=False).encode("utf-8"))
            return

        # API: Direct CSV export
        if self.path == "/api/export-csv":
            enquiries = self.load_enquiries()
            csv_lines = ["Date,Name,Company,Email,Phone,Product,Message"]
            for e in enquiries:
                date = (e.get("server_received_at") or e.get("timestamp") or "").replace('"', '""')
                name = (e.get("name") or "").replace('"', '""')
                comp = (e.get("company") or "").replace('"', '""')
                email = (e.get("email") or "").replace('"', '""')
                phone = (e.get("phone") or "").replace('"', '""')
                prod = (e.get("product") or "").replace('"', '""')
                msg = (e.get("message") or "").replace('"', '""').replace('\n', ' ')
                csv_lines.append(f'"{date}","{name}","{comp}","{email}","{phone}","{prod}","{msg}"')
            
            csv_data = "\n".join(csv_lines).encode("utf-8-sig")
            self.send_response(200)
            self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header("Content-Disposition", 'attachment; filename="bhagwati_leads.csv"')
            self.end_headers()
            self.wfile.write(csv_data)
            return

        # Fallback to local files (e.g. if custom images/ exist on disk)
        super().do_GET()

    def do_POST(self):
        if self.path == "/api/enquiries":
            content_length = int(self.headers.get("Content-Length", 0))
            post_data = self.rfile.read(content_length)

            try:
                data = json.loads(post_data.decode("utf-8"))
                data["server_received_at"] = datetime.now().isoformat()
                data["client_ip"] = self.client_address[0]
                if "status" not in data:
                    data["status"] = "new"

                with DATA_LOCK:
                    enquiries = self.load_enquiries_unlocked()
                    enquiries.append(data)
                    self.save_enquiries_unlocked(enquiries)

                print(f"[NEW LEAD] From {data.get('name')} ({data.get('company')}) | Phone: {data.get('phone')} | Product: {data.get('product')}")

                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                response = {"status": "success", "message": "Enquiry recorded successfully"}
                self.wfile.write(json.dumps(response).encode("utf-8"))
            except Exception as e:
                self.send_response(400)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                response = {"status": "error", "message": str(e)}
                self.wfile.write(json.dumps(response).encode("utf-8"))
        else:
            self.send_error(404, "Endpoint not found")

    def load_enquiries(self):
        with DATA_LOCK:
            return self.load_enquiries_unlocked()

    def load_enquiries_unlocked(self):
        for path in (DATA_FILE, BACKUP_FILE):
            if os.path.exists(path):
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        if isinstance(data, list):
                            return data
                except Exception as e:
                    print(f"[WARN] Could not read {path}: {e}")
        return []

    def save_enquiries_unlocked(self, enquiries):
        tmp_file = DATA_FILE + ".tmp"
        with open(tmp_file, "w", encoding="utf-8") as f:
            json.dump(enquiries, f, indent=2, ensure_ascii=False)
        os.replace(tmp_file, DATA_FILE)
        # Keep an automatic backup so enquiries are never lost
        try:
            tmp_backup = BACKUP_FILE + ".tmp"
            with open(tmp_backup, "w", encoding="utf-8") as f:
                json.dump(enquiries, f, indent=2, ensure_ascii=False)
            os.replace(tmp_backup, BACKUP_FILE)
        except Exception as e:
            print(f"[WARN] Backup write failed: {e}")

def open_browser():
    try:
        webbrowser.open(f"http://localhost:{PORT}")
    except Exception:
        pass

def main():
    os.chdir(BASE_DIR)
    socketserver.TCPServer.allow_reuse_address = True
    
    # Detect if running locally or on a server
    IS_LOCAL = os.environ.get("RENDER") is None and os.environ.get("RAILWAY_ENVIRONMENT") is None
    
    with socketserver.TCPServer(("0.0.0.0", PORT), BhagwatiAppHandler) as httpd:
        public_url = os.environ.get("RENDER_EXTERNAL_URL", f"http://localhost:{PORT}")
        print("=" * 65)
        print(" BHAGWATI PTFE CABLES - ALL-IN-ONE PYTHON WEB APPLICATION")
        print("=" * 65)
        print(f" * Server running at: {public_url}")
        print(f" * Leads database:    {DATA_FILE}")
        print(f" * Admin Portal:      {public_url}/admin")
        print(f" * View Leads API:    {public_url}/api/enquiries")
        print(f" * Export CSV:        {public_url}/api/export-csv")
        if IS_LOCAL:
            print(" * Opening browser automatically in 1 second...")
            threading.Timer(1.0, open_browser).start()
        else:
            print(" * Running in PRODUCTION mode (browser open skipped)")
        print(" * Press Ctrl+C to stop.")
        print("=" * 65)
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped gracefully.")

if __name__ == "__main__":
    main()

