"""TP6 — Secure Communications page (TCP/SSL, Bluetooth, UDP Chat, E-Voting)."""
import threading
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea, QFrame,
    QStackedWidget, QComboBox, QLineEdit, QSpinBox, QTextEdit,
)
from PySide6.QtCore import Qt, Signal, QObject

from app.theme.colors import Colors
from app.theme.fonts import Fonts
from app.ui.widgets.crypto_card import CryptoCard
from app.ui.widgets.action_button import ActionButton
from app.utils.logger import log


class _LogBridge(QObject):
    """Thread-safe signal to push logs from background threads to QTextEdit."""
    sig = Signal(str, object)  # (message, target_log_widget)


class SecureCommPage(QScrollArea):
    """TP6: Secure Communications — 4 exercises."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setStyleSheet("QScrollArea{border:none;background:transparent;}")

        root = QWidget()
        self._root_lay = QVBoxLayout(root)
        self._root_lay.setContentsMargins(0, 0, 0, 40)
        self._root_lay.setSpacing(0)
        self.setWidget(root)

        self._log_bridge = _LogBridge()
        self._log_bridge.sig.connect(self._on_log)

        self._tcp_server = None
        self._tcp_client = None
        self._udp_chat_obj = None
        self._voting = None

        self._build_header()
        self._build_body()

    # ── helpers ────────────────────────────────
    def _emit_log(self, widget, msg):
        self._log_bridge.sig.emit(msg, widget)

    def _on_log(self, msg, widget):
        if widget and hasattr(widget, 'append'):
            widget.append(msg)
        log.info(msg)

    def _make_terminal(self, min_h=200):
        t = QTextEdit()
        t.setReadOnly(True)
        t.setFont(Fonts.mono(11))
        t.setMinimumHeight(min_h)
        t.setStyleSheet(f"""
            QTextEdit {{
                background-color: {Colors.BG_TERMINAL};
                color: {Colors.TEXT_TERMINAL};
                border: 1px solid {Colors.BORDER_LIGHT};
                border-radius: 10px; padding: 16px;
                font-size: 14px; line-height: 1.6;
            }}
        """)
        return t

    def _section(self, title_text):
        """Create a styled section frame with title."""
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {Colors.BG_CARD};
                border: 1px solid {Colors.BORDER_LIGHT};
                border-radius: 14px;
            }}
        """)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(20, 16, 20, 16)
        lay.setSpacing(12)
        if title_text:
            lbl = QLabel(title_text)
            lbl.setFont(Fonts.sans(13, bold=True))
            lbl.setStyleSheet(f"color:{Colors.ACCENT_CYAN};border:none;background:transparent;")
            lay.addWidget(lbl)
        return frame, lay

    # ── header ─────────────────────────────────
    def _build_header(self):
        banner = QFrame()
        banner.setFixedHeight(100)
        banner.setObjectName("comm_banner")
        banner.setStyleSheet(f"""
            QFrame#comm_banner {{
                background: transparent;
                border-left: 4px solid {Colors.ACCENT_CYAN};
                border-bottom: 1px solid {Colors.BORDER};
                padding-left: 8px;
            }}
        """)
        bl = QVBoxLayout(banner)
        bl.setContentsMargins(35, 0, 35, 0)
        bl.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        t = QLabel("📡  Secure Communications")
        t.setFont(Fonts.sans(24, bold=True))
        t.setStyleSheet(f"color:#fff;font-family:'Segoe UI Emoji',{Fonts.SANS_FONT};border:none;")
        s = QLabel("TP6 — TCP/SSL · Bluetooth · UDP Chat · Homomorphic E-Voting")
        s.setFont(Fonts.sans(11))
        s.setStyleSheet(f"color:{Colors.TEXT_SECONDARY};border:none;")
        bl.addWidget(t)
        bl.addWidget(s)
        self._root_lay.addWidget(banner)

    # ── body ───────────────────────────────────
    def _build_body(self):
        body = QWidget()
        self._body_lay = QVBoxLayout(body)
        self._body_lay.setContentsMargins(35, 24, 35, 0)
        self._body_lay.setSpacing(20)
        self._root_lay.addWidget(body)

        # cards
        row = QHBoxLayout()
        row.setSpacing(12)
        items = [
            ("tcp",  "6.1 TCP/SSL",   "Sockets sécurisés",  "🔒"),
            ("bt",   "6.2 Bluetooth", "RFCOMM sécurisé",    "📶"),
            ("udp",  "6.3 UDP Chat",  "Chat AES-GCM",       "💬"),
            ("vote", "6.4 E-Voting",  "Vote homomorphique", "🗳️"),
        ]
        self._cards = {}
        for k, t, d, ic in items:
            c = CryptoCard(k, t, d, ic, Colors.ACCENT_CYAN)
            c.selected.connect(self._switch)
            self._cards[k] = c
            row.addWidget(c)
        self._cards["tcp"].set_active(True)
        self._body_lay.addLayout(row)

        # stack
        self._stack = QStackedWidget()
        self._panels = {
            "tcp":  self._panel_tcp(),
            "bt":   self._panel_bt(),
            "udp":  self._panel_udp(),
            "vote": self._panel_vote(),
        }
        for p in self._panels.values():
            self._stack.addWidget(p)
        self._body_lay.addWidget(self._stack)

    def _switch(self, key):
        for k, c in self._cards.items():
            c.set_active(k == key)
        self._stack.setCurrentWidget(self._panels[key])

    # ═══════════════════════════════════════════
    #  6.1 TCP/SSL — Real-time Encrypted Chat
    # ═══════════════════════════════════════════
    def _panel_tcp(self):
        w = QWidget()
        ml = QVBoxLayout(w)
        ml.setSpacing(16)
        ml.setContentsMargins(0, 0, 0, 0)

        # ── Role selector ──────────────────────
        sec_role, lay_role = self._section("🎭  Choisir le Rôle")

        role_row = QHBoxLayout()
        role_row.setSpacing(12)

        # Role toggle
        role_frame = QFrame()
        role_frame.setFixedSize(240, 38)
        role_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {Colors.BG_INPUT};
                border: 1px solid {Colors.BORDER};
                border-radius: 10px;
            }}
        """)
        role_layout = QHBoxLayout(role_frame)
        role_layout.setContentsMargins(3, 3, 3, 3)
        role_layout.setSpacing(3)

        from PySide6.QtWidgets import QPushButton
        self._tcp_btn_server = QPushButton("🖥️  Server")
        self._tcp_btn_client = QPushButton("👤  Client")
        for btn in (self._tcp_btn_server, self._tcp_btn_client):
            btn.setFixedHeight(32)
            btn.setFont(Fonts.sans(11, bold=True))
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self._tcp_role = "server"
        self._update_tcp_role_style()

        self._tcp_btn_server.clicked.connect(lambda: self._set_tcp_role("server"))
        self._tcp_btn_client.clicked.connect(lambda: self._set_tcp_role("client"))

        role_layout.addWidget(self._tcp_btn_server)
        role_layout.addWidget(self._tcp_btn_client)
        role_row.addWidget(role_frame)
        role_row.addStretch()
        lay_role.addLayout(role_row)
        ml.addWidget(sec_role)

        # ── Config section ─────────────────────
        sec, lay = self._section("⚙️  Configuration")

        r1 = QHBoxLayout()
        self._tcp_host_label = QLabel("Bind:")
        r1.addWidget(self._tcp_host_label)
        self._tcp_host = QLineEdit("0.0.0.0")
        self._tcp_host.setFixedWidth(160)
        self._tcp_host.setPlaceholderText("0.0.0.0 (server) ou IP (client)")
        r1.addWidget(self._tcp_host)
        r1.addWidget(QLabel("Port:"))
        self._tcp_port = QSpinBox()
        self._tcp_port.setRange(1024, 65535)
        self._tcp_port.setValue(9443)
        r1.addWidget(self._tcp_port)
        r1.addStretch()
        lay.addLayout(r1)

        # IP info label
        from app.services.secure_comm import get_local_ip
        self._tcp_ip_info = QLabel(f"🌐 Ton IP LAN : {get_local_ip()}")
        self._tcp_ip_info.setFont(Fonts.mono(11))
        self._tcp_ip_info.setStyleSheet(
            f"color: {Colors.ACCENT_EMERALD}; border: none; background: transparent; padding: 4px 0;"
        )
        lay.addWidget(self._tcp_ip_info)
        ml.addWidget(sec)

        # ── Action buttons ─────────────────────
        sec2, lay2 = self._section("🚀  Contrôles")
        r2 = QHBoxLayout()
        self._tcp_start_btn = ActionButton("Démarrer Server", "primary", "🚀")
        self._tcp_start_btn.clicked.connect(self._tcp_start_server)
        r2.addWidget(self._tcp_start_btn)

        self._tcp_connect_btn = ActionButton("Connecter au Server", "primary", "🔗")
        self._tcp_connect_btn.clicked.connect(self._tcp_connect)
        self._tcp_connect_btn.setVisible(False)
        r2.addWidget(self._tcp_connect_btn)

        self._tcp_stop_btn = ActionButton("Stop / Déconnecter", "danger", "🛑")
        self._tcp_stop_btn.clicked.connect(self._tcp_stop_or_disconnect)
        r2.addWidget(self._tcp_stop_btn)

        # Status
        self._tcp_status = QLabel("⚪ Offline")
        self._tcp_status.setFont(Fonts.sans(11, bold=True))
        self._tcp_status.setStyleSheet(f"color: {Colors.TEXT_MUTED}; border: none; background: transparent;")
        r2.addWidget(self._tcp_status)
        r2.addStretch()
        lay2.addLayout(r2)
        ml.addWidget(sec2)

        # ── Chat area ──────────────────────────
        sec3, lay3 = self._section("💬  Chat Chiffré (TLS)")
        self._tcp_chat = QTextEdit()
        self._tcp_chat.setReadOnly(True)
        self._tcp_chat.setFont(Fonts.mono(12))
        self._tcp_chat.setMinimumHeight(250)
        self._tcp_chat.setStyleSheet(f"""
            QTextEdit {{
                background-color: {Colors.BG_TERMINAL};
                color: {Colors.TEXT_TERMINAL};
                border: 1px solid {Colors.BORDER};
                border-radius: 10px;
                padding: 16px;
                font-size: 13px;
            }}
        """)
        lay3.addWidget(self._tcp_chat)

        # Message input row
        mr = QHBoxLayout()
        self._tcp_msg = QLineEdit()
        self._tcp_msg.setPlaceholderText("Tape ton message chiffré ici…")
        self._tcp_msg.setMinimumHeight(40)
        self._tcp_msg.setFont(Fonts.sans(12))
        self._tcp_msg.setStyleSheet(f"""
            QLineEdit {{
                background-color: {Colors.BG_INPUT};
                color: {Colors.TEXT_PRIMARY};
                border: 1px solid {Colors.BORDER};
                border-radius: 10px;
                padding: 8px 16px;
            }}
            QLineEdit:focus {{
                border-color: {Colors.ACCENT_CYAN};
            }}
        """)
        self._tcp_msg.returnPressed.connect(self._tcp_send)
        mr.addWidget(self._tcp_msg, 1)
        sb = ActionButton("Envoyer", "success", "📤")
        sb.clicked.connect(self._tcp_send)
        mr.addWidget(sb)
        lay3.addLayout(mr)
        ml.addWidget(sec3)

        # ── System log ─────────────────────────
        self._tcp_log = self._make_terminal(120)
        ml.addWidget(self._tcp_log)

        return w

    def _update_tcp_role_style(self):
        active = f"""
            QPushButton {{
                background-color: {Colors.ACCENT_CYAN};
                color: #ffffff;
                border: none;
                border-radius: 8px;
                font-weight: 700;
                outline: none;
            }}
        """
        inactive = f"""
            QPushButton {{
                background-color: transparent;
                color: {Colors.TEXT_MUTED};
                border: none;
                border-radius: 8px;
                outline: none;
            }}
            QPushButton:hover {{
                color: {Colors.TEXT_PRIMARY};
                background-color: {Colors.BG_HOVER};
            }}
        """
        if self._tcp_role == "server":
            self._tcp_btn_server.setStyleSheet(active)
            self._tcp_btn_client.setStyleSheet(inactive)
        else:
            self._tcp_btn_server.setStyleSheet(inactive)
            self._tcp_btn_client.setStyleSheet(active)

    def _set_tcp_role(self, role):
        self._tcp_role = role
        self._update_tcp_role_style()
        if role == "server":
            # Auto-disconnect client if switching to server mode
            if self._tcp_client:
                self._tcp_client.disconnect()
                self._tcp_client = None
                self._tcp_log.append("🔄 Client déconnecté (passage en mode Server)")
            self._tcp_host.setText("0.0.0.0")
            self._tcp_host_label.setText("Bind:")
            self._tcp_start_btn.setVisible(True)
            self._tcp_connect_btn.setVisible(False)
        else:
            # Auto-stop server if switching to client mode
            if self._tcp_server and self._tcp_server.is_running:
                self._tcp_server.stop()
                self._tcp_server = None
                self._tcp_log.append("🔄 Server arrêté (passage en mode Client)")
            self._tcp_host.setText("")
            self._tcp_host.setPlaceholderText("IP du serveur (ex: 192.168.1.xx)")
            self._tcp_host_label.setText("Server IP:")
            self._tcp_start_btn.setVisible(False)
            self._tcp_connect_btn.setVisible(True)

    def _tcp_to_log(self, msg):
        self._emit_log(self._tcp_log, msg)

    def _tcp_on_message(self, sender, msg):
        """Called when a message is received — display in chat area."""
        color = Colors.ACCENT_CYAN if "Server" in sender else Colors.ACCENT_EMERALD
        if "Moi" in sender:
            color = Colors.ACCENT_BLUE
        html = (
            f'<div style="margin: 4px 0;">'
            f'<span style="color: {color}; font-weight: 700; font-size: 12px;">{sender}</span> '
            f'<span style="color: {Colors.TEXT_PRIMARY}; font-size: 13px;">{msg}</span>'
            f'</div>'
        )
        self._emit_log(self._tcp_chat, html)

    def _tcp_start_server(self):
        from app.services.secure_comm import SecureTCPServer
        # Stop existing server first to avoid multiple binds on same port
        if self._tcp_server and self._tcp_server.is_running:
            self._tcp_server.stop()
            self._tcp_server = None
            import time; time.sleep(0.3)  # Let OS release the port
        h, p = self._tcp_host.text() or "0.0.0.0", self._tcp_port.value()
        self._tcp_server = SecureTCPServer(
            h, p, on_message=self._tcp_on_message, on_log=self._tcp_to_log
        )
        def task():
            r = self._tcp_server.start()
            self._emit_log(self._tcp_log, f"{'✅' if r.success else '❌'} {r.message}")
            if r.success:
                self._emit_log(self._tcp_chat,
                    f'<div style="color: {Colors.ACCENT_EMERALD}; font-style: italic;">'
                    f'🔒 Server TLS démarré — en attente de clients…</div>'
                )
        threading.Thread(target=task, daemon=True).start()
        self._tcp_status.setText("🟢 Server ON")
        self._tcp_status.setStyleSheet(f"color: {Colors.ACCENT_EMERALD}; border: none; background: transparent;")

    def _tcp_connect(self):
        from app.services.secure_comm import SecureTCPClient
        h = self._tcp_host.text().strip()
        if not h:
            self._tcp_log.append("❌ Entre l'IP du serveur")
            return
        p = self._tcp_port.value()
        # Force-stop local server to avoid connecting to ourselves
        if self._tcp_server and self._tcp_server.is_running:
            self._tcp_server.stop()
            self._tcp_server = None
            self._tcp_log.append("🔄 Server local arrêté avant connexion client")
            import time; time.sleep(0.3)
        # Disconnect existing client first
        if self._tcp_client:
            self._tcp_client.disconnect()
            self._tcp_client = None
        self._tcp_client = SecureTCPClient(
            h, p, on_message=self._tcp_on_message, on_log=self._tcp_to_log
        )
        def task():
            r = self._tcp_client.connect()
            self._emit_log(self._tcp_log, f"{'✅' if r.success else '❌'} {r.message}")
            if r.success:
                self._emit_log(self._tcp_chat,
                    f'<div style="color: {Colors.ACCENT_EMERALD}; font-style: italic;">'
                    f'🔗 Connecté au serveur {h}:{p} via TLS</div>'
                )
        threading.Thread(target=task, daemon=True).start()
        self._tcp_status.setText("🟢 Connected")
        self._tcp_status.setStyleSheet(f"color: {Colors.ACCENT_EMERALD}; border: none; background: transparent;")

    def _tcp_stop_or_disconnect(self):
        if self._tcp_role == "server" and self._tcp_server:
            r = self._tcp_server.stop()
            self._tcp_log.append(f"{'✅' if r.success else '❌'} {r.message}")
            self._tcp_server = None
        elif self._tcp_client:
            r = self._tcp_client.disconnect()
            self._tcp_log.append(f"{'✅' if r.success else '❌'} {r.message}")
            self._tcp_client = None
        self._tcp_status.setText("⚪ Offline")
        self._tcp_status.setStyleSheet(f"color: {Colors.TEXT_MUTED}; border: none; background: transparent;")

    def _tcp_send(self):
        msg = self._tcp_msg.text().strip()
        if not msg:
            return
        self._tcp_msg.clear()
        if self._tcp_role == "server":
            if not self._tcp_server or not self._tcp_server.is_running:
                self._tcp_log.append("❌ Server pas démarré")
                return
            def task():
                r = self._tcp_server.send_to_all(msg)
                if not r.success:
                    self._emit_log(self._tcp_log, f"❌ {r.message}")
            threading.Thread(target=task, daemon=True).start()
        else:
            if not self._tcp_client:
                self._tcp_log.append("❌ Pas connecté au serveur")
                return
            def task():
                r = self._tcp_client.send(msg)
                if not r.success:
                    self._emit_log(self._tcp_log, f"❌ {r.message}")
            threading.Thread(target=task, daemon=True).start()

    # ═══════════════════════════════════════════
    #  6.2 Bluetooth RFCOMM
    # ═══════════════════════════════════════════
    def _panel_bt(self):
        w = QWidget()
        ml = QVBoxLayout(w)
        ml.setSpacing(16)
        ml.setContentsMargins(0, 0, 0, 0)

        # ── Requirements ───────────────────────
        sec0, lay0 = self._section("📋  Prérequis")
        reqs = [
            "1. Adaptateur Bluetooth physique activé",
            "2. pip install pybluez (Windows: nécessite VS Build Tools)",
            "3. Appareil cible apparié dans les paramètres Windows",
        ]
        for r in reqs:
            lbl = QLabel(r)
            lbl.setFont(Fonts.sans(11))
            lbl.setStyleSheet(f"color:{Colors.TEXT_SECONDARY};border:none;background:transparent;")
            lay0.addWidget(lbl)
        ml.addWidget(sec0)

        # ── Scan section ───────────────────────
        sec1, lay1 = self._section("📶  Appareils Bluetooth")
        sr = QHBoxLayout()
        sb = ActionButton("Scanner", "primary", "📶")
        sb.clicked.connect(self._bt_scan)
        sr.addWidget(sb)
        self._bt_status = QLabel("⚪ Non scanné")
        self._bt_status.setFont(Fonts.sans(11, bold=True))
        self._bt_status.setStyleSheet(f"color:{Colors.TEXT_MUTED};border:none;background:transparent;")
        sr.addWidget(self._bt_status)
        sr.addStretch()
        lay1.addLayout(sr)

        self._bt_devices = QComboBox()
        self._bt_devices.addItem("Aucun — scanner d'abord")
        self._bt_devices.setStyleSheet(f"""
            QComboBox {{
                background-color: {Colors.BG_INPUT}; color: {Colors.TEXT_PRIMARY};
                border: 1px solid {Colors.BORDER}; border-radius: 8px; padding: 6px 10px;
            }}
        """)
        lay1.addWidget(self._bt_devices)

        cr = QHBoxLayout()
        cb = ActionButton("Connecter", "success", "🔗")
        cb.clicked.connect(self._bt_connect)
        cr.addWidget(cb)
        db = ActionButton("Déconnecter", "danger", "🔌")
        db.clicked.connect(self._bt_disconnect)
        cr.addWidget(db)
        cr.addStretch()
        lay1.addLayout(cr)
        ml.addWidget(sec1)

        # ── Chat area ──────────────────────────
        sec2, lay2 = self._section("💬  Chat Bluetooth")
        self._bt_chat = QTextEdit()
        self._bt_chat.setReadOnly(True)
        self._bt_chat.setFont(Fonts.mono(12))
        self._bt_chat.setMinimumHeight(200)
        self._bt_chat.setStyleSheet(f"""
            QTextEdit {{
                background-color: {Colors.BG_TERMINAL}; color: {Colors.TEXT_TERMINAL};
                border: 1px solid {Colors.BORDER}; border-radius: 10px; padding: 16px;
            }}
        """)
        lay2.addWidget(self._bt_chat)

        mr = QHBoxLayout()
        self._bt_msg = QLineEdit()
        self._bt_msg.setPlaceholderText("Message Bluetooth…")
        self._bt_msg.setMinimumHeight(40)
        self._bt_msg.setFont(Fonts.sans(12))
        self._bt_msg.setStyleSheet(f"""
            QLineEdit {{
                background-color: {Colors.BG_INPUT}; color: {Colors.TEXT_PRIMARY};
                border: 1px solid {Colors.BORDER}; border-radius: 10px; padding: 8px 16px;
            }}
        """)
        self._bt_msg.returnPressed.connect(self._bt_send)
        mr.addWidget(self._bt_msg, 1)
        snd = ActionButton("Envoyer", "success", "📤")
        snd.clicked.connect(self._bt_send)
        mr.addWidget(snd)
        lay2.addLayout(mr)
        ml.addWidget(sec2)

        # System log
        self._bt_log = self._make_terminal(100)
        ml.addWidget(self._bt_log)
        return w

    def _bt_scan(self):
        self._bt_log.append("📶 Scanning…")
        self._bt_status.setText("🔄 Scanning…")
        self._bt_status.setStyleSheet(f"color:{Colors.ACCENT_ORANGE};border:none;background:transparent;")
        def task():
            try:
                import bluetooth
                devs = bluetooth.discover_devices(duration=4, lookup_names=True)
                self._emit_log(self._bt_log, f"✅ {len(devs)} appareil(s) trouvé(s)")
                for addr, name in devs:
                    self._emit_log(self._bt_log, f"  📱 {name} — {addr}")
                if not devs:
                    self._emit_log(self._bt_log, "⚠️ Aucun appareil détecté")
            except ImportError:
                self._emit_log(self._bt_log, "❌ PyBluez non installé → pip install pybluez")
            except Exception as e:
                self._emit_log(self._bt_log, f"❌ Erreur: {e}")
        threading.Thread(target=task, daemon=True).start()

    def _bt_connect(self):
        self._bt_chat.append(f'<div style="color:{Colors.ACCENT_ORANGE};font-style:italic;">'
                             f'⚠️ Connexion Bluetooth nécessite PyBluez + appareil apparié</div>')

    def _bt_disconnect(self):
        self._bt_chat.append(f'<div style="color:{Colors.TEXT_MUTED};font-style:italic;">'
                             f'🔌 Déconnecté</div>')

    def _bt_send(self):
        msg = self._bt_msg.text().strip()
        if not msg:
            return
        self._bt_msg.clear()
        self._bt_chat.append(
            f'<div style="color:{Colors.ACCENT_ORANGE};font-style:italic;">'
            f'⚠️ Envoi Bluetooth nécessite PyBluez + appareil connecté</div>'
        )

    # ═══════════════════════════════════════════
    #  6.3 UDP Chat — AES-256-GCM Real-time
    # ═══════════════════════════════════════════
    def _panel_udp(self):
        w = QWidget()
        ml = QVBoxLayout(w)
        ml.setSpacing(16)
        ml.setContentsMargins(0, 0, 0, 0)

        # ── Key section ────────────────────────
        sec1, lay1 = self._section("🔑  Clé Partagée AES-256")
        note = QLabel("⚠️  Les 2 PCs doivent avoir la MÊME clé — copie-la et partage-la")
        note.setFont(Fonts.sans(10))
        note.setWordWrap(True)
        note.setStyleSheet(f"color:{Colors.ACCENT_ORANGE};border:none;background:transparent;")
        lay1.addWidget(note)
        kr = QHBoxLayout()
        self._udp_key = QLineEdit()
        self._udp_key.setPlaceholderText("Clé AES-256 (hex) — générer ou coller")
        self._udp_key.setFont(Fonts.mono(10))
        self._udp_key.setStyleSheet(f"""
            QLineEdit {{
                background-color: {Colors.BG_INPUT}; color: {Colors.TEXT_PRIMARY};
                border: 1px solid {Colors.BORDER}; border-radius: 8px; padding: 6px 10px;
            }}
        """)
        kr.addWidget(self._udp_key, 1)
        gk = ActionButton("Générer", "primary", "🔑")
        gk.clicked.connect(self._udp_gen_key)
        kr.addWidget(gk)
        lay1.addLayout(kr)
        ml.addWidget(sec1)

        # ── Network config ─────────────────────
        sec2, lay2 = self._section("📡  Configuration Réseau")
        from app.services.secure_comm import get_local_ip
        ip_lbl = QLabel(f"🌐 Ton IP LAN : {get_local_ip()}")
        ip_lbl.setFont(Fonts.mono(11))
        ip_lbl.setStyleSheet(f"color:{Colors.ACCENT_EMERALD};border:none;background:transparent;")
        lay2.addWidget(ip_lbl)

        nr = QHBoxLayout()
        nr.addWidget(QLabel("Mon port:"))
        self._udp_lport = QSpinBox()
        self._udp_lport.setRange(1024, 65535)
        self._udp_lport.setValue(9500)
        nr.addWidget(self._udp_lport)
        nr.addSpacing(20)
        nr.addWidget(QLabel("IP cible:"))
        self._udp_thost = QLineEdit()
        self._udp_thost.setPlaceholderText("IP de l'autre PC")
        self._udp_thost.setFixedWidth(150)
        nr.addWidget(self._udp_thost)
        nr.addWidget(QLabel("Port cible:"))
        self._udp_tport = QSpinBox()
        self._udp_tport.setRange(1024, 65535)
        self._udp_tport.setValue(9500)
        nr.addWidget(self._udp_tport)
        nr.addStretch()
        lay2.addLayout(nr)

        # Controls
        cr = QHBoxLayout()
        bl = ActionButton("Démarrer Écoute", "primary", "📡")
        bl.clicked.connect(self._udp_start)
        cr.addWidget(bl)
        bs = ActionButton("Arrêter", "danger", "🛑")
        bs.clicked.connect(self._udp_stop)
        cr.addWidget(bs)
        self._udp_status = QLabel("⚪ Offline")
        self._udp_status.setFont(Fonts.sans(11, bold=True))
        self._udp_status.setStyleSheet(f"color:{Colors.TEXT_MUTED};border:none;background:transparent;")
        cr.addWidget(self._udp_status)
        cr.addStretch()
        lay2.addLayout(cr)
        ml.addWidget(sec2)

        # ── Chat area ──────────────────────────
        sec3, lay3 = self._section("💬  Chat Chiffré (AES-GCM)")
        self._udp_chat = QTextEdit()
        self._udp_chat.setReadOnly(True)
        self._udp_chat.setFont(Fonts.mono(12))
        self._udp_chat.setMinimumHeight(250)
        self._udp_chat.setStyleSheet(f"""
            QTextEdit {{
                background-color: {Colors.BG_TERMINAL}; color: {Colors.TEXT_TERMINAL};
                border: 1px solid {Colors.BORDER}; border-radius: 10px; padding: 16px;
            }}
        """)
        lay3.addWidget(self._udp_chat)

        mr = QHBoxLayout()
        self._udp_msg = QLineEdit()
        self._udp_msg.setPlaceholderText("Message chiffré AES-GCM…")
        self._udp_msg.setMinimumHeight(40)
        self._udp_msg.setFont(Fonts.sans(12))
        self._udp_msg.setStyleSheet(f"""
            QLineEdit {{
                background-color: {Colors.BG_INPUT}; color: {Colors.TEXT_PRIMARY};
                border: 1px solid {Colors.BORDER}; border-radius: 10px; padding: 8px 16px;
            }}
            QLineEdit:focus {{ border-color: {Colors.ACCENT_CYAN}; }}
        """)
        self._udp_msg.returnPressed.connect(self._udp_send)
        mr.addWidget(self._udp_msg, 1)
        snd = ActionButton("Envoyer", "success", "📤")
        snd.clicked.connect(self._udp_send)
        mr.addWidget(snd)
        lay3.addLayout(mr)
        ml.addWidget(sec3)

        # System log
        self._udp_log = self._make_terminal(100)
        ml.addWidget(self._udp_log)
        return w

    def _udp_to_log(self, msg):
        self._emit_log(self._udp_log, msg)

    def _udp_on_message(self, sender, msg):
        color = Colors.ACCENT_BLUE if sender == "Moi" else Colors.ACCENT_EMERALD
        html = (
            f'<div style="margin:4px 0;">'
            f'<span style="color:{color};font-weight:700;font-size:12px;">{sender}</span> '
            f'<span style="color:{Colors.TEXT_PRIMARY};font-size:13px;">{msg}</span>'
            f'</div>'
        )
        self._emit_log(self._udp_chat, html)

    def _udp_gen_key(self):
        from app.services.secure_comm import SecureUDPChat
        if not self._udp_chat_obj:
            self._udp_chat_obj = SecureUDPChat(on_message=self._udp_on_message, on_log=self._udp_to_log)
        hk = self._udp_chat_obj.generate_key()
        self._udp_key.setText(hk)

    def _udp_start(self):
        from app.services.secure_comm import SecureUDPChat
        port = self._udp_lport.value()
        if not self._udp_chat_obj:
            self._udp_chat_obj = SecureUDPChat(port, on_message=self._udp_on_message, on_log=self._udp_to_log)
        else:
            self._udp_chat_obj.local_port = port
        kh = self._udp_key.text().strip()
        if kh:
            self._udp_chat_obj.set_key(kh)
        r = self._udp_chat_obj.start_listener()
        self._udp_log.append(f"{'✅' if r.success else '❌'} {r.message}")
        if r.success:
            self._udp_status.setText("🟢 Listening")
            self._udp_status.setStyleSheet(f"color:{Colors.ACCENT_EMERALD};border:none;background:transparent;")
            self._emit_log(self._udp_chat,
                f'<div style="color:{Colors.ACCENT_EMERALD};font-style:italic;">📡 Écoute active — en attente de messages…</div>')

    def _udp_stop(self):
        if self._udp_chat_obj:
            self._udp_chat_obj.stop()
            self._udp_log.append("🛑 UDP arrêté")
        self._udp_status.setText("⚪ Offline")
        self._udp_status.setStyleSheet(f"color:{Colors.TEXT_MUTED};border:none;background:transparent;")

    def _udp_send(self):
        msg = self._udp_msg.text().strip()
        if not msg:
            return
        self._udp_msg.clear()
        if not self._udp_chat_obj:
            from app.services.secure_comm import SecureUDPChat
            self._udp_chat_obj = SecureUDPChat(on_message=self._udp_on_message, on_log=self._udp_to_log)
        kh = self._udp_key.text().strip()
        if kh and not self._udp_chat_obj._key:
            self._udp_chat_obj.set_key(kh)
        h = self._udp_thost.text().strip()
        if not h:
            self._udp_log.append("❌ Entre l'IP cible")
            return
        p = self._udp_tport.value()
        r = self._udp_chat_obj.send_message(h, p, msg)
        if not r.success:
            self._udp_log.append(f"❌ {r.message}")

    # ═══════════════════════════════════════════
    #  6.4 E-Voting Paillier
    # ═══════════════════════════════════════════
    def _panel_vote(self):
        w = QWidget()
        ml = QVBoxLayout(w)
        ml.setSpacing(16)
        ml.setContentsMargins(0, 0, 0, 0)

        # config
        sec1, lay1 = self._section("🏛️  Configuration Élection")
        cr = QHBoxLayout()
        cr.addWidget(QLabel("Candidats:"))
        self._v_cands = QLineEdit("Alice, Bob, Charlie")
        cr.addWidget(self._v_cands, 1)
        cr.addWidget(QLabel("Bits:"))
        self._v_bits = QComboBox()
        self._v_bits.addItems(["256", "512", "1024"])
        self._v_bits.setCurrentText("512")
        cr.addWidget(self._v_bits)
        lay1.addLayout(cr)
        ib = ActionButton("Initialiser le Système", "primary", "🏛️")
        ib.clicked.connect(self._vote_init)
        lay1.addWidget(ib)
        ml.addWidget(sec1)

        # vote
        sec2, lay2 = self._section("🗳️  Voter")
        vr = QHBoxLayout()
        vr.addWidget(QLabel("Voter ID:"))
        self._v_id = QLineEdit()
        self._v_id.setPlaceholderText("Identifiant unique")
        vr.addWidget(self._v_id, 1)
        vr.addWidget(QLabel("Pour:"))
        self._v_choice = QComboBox()
        self._v_choice.addItems(["Alice", "Bob", "Charlie"])
        vr.addWidget(self._v_choice)
        cb = ActionButton("Voter", "success", "🗳️")
        cb.clicked.connect(self._vote_cast)
        vr.addWidget(cb)
        lay2.addLayout(vr)
        ml.addWidget(sec2)

        # tally
        sec3, lay3 = self._section("📊  Résultats")
        tb = ActionButton("Déchiffrer & Compter", "primary", "📊")
        tb.clicked.connect(self._vote_tally)
        lay3.addWidget(tb)
        ml.addWidget(sec3)

        self._vote_log = self._make_terminal(250)
        ml.addWidget(self._vote_log)
        clr = ActionButton("Clear", "ghost", "🧹")
        clr.clicked.connect(self._vote_log.clear)
        ml.addWidget(clr)
        return w

    def _vote_to_log(self, msg):
        self._emit_log(self._vote_log, msg)

    def _vote_init(self):
        from app.services.secure_comm import SecureVoting
        cands = [c.strip() for c in self._v_cands.text().split(",") if c.strip()]
        if len(cands) < 2:
            self._vote_log.append("❌ Il faut au moins 2 candidats")
            return
        bits = int(self._v_bits.currentText())
        self._vote_log.append(f"⏳ Génération clés Paillier {bits}-bit…")
        self._voting = SecureVoting(cands, bits, on_log=self._vote_to_log)
        self._v_choice.clear()
        self._v_choice.addItems(cands)

        def task():
            r = self._voting.initialize()
            self._emit_log(self._vote_log,
                           f"{'✅' if r.success else '❌'} {r.message}")
        threading.Thread(target=task, daemon=True).start()

    def _vote_cast(self):
        if not self._voting:
            self._vote_log.append("❌ Initialiser d'abord")
            return
        vid = self._v_id.text().strip()
        if not vid:
            self._vote_log.append("❌ Entrer un Voter ID")
            return
        cand = self._v_choice.currentText()
        r = self._voting.cast_vote(vid, cand)
        self._vote_log.append(f"{'✅' if r.success else '❌'} {r.message}")

    def _vote_tally(self):
        if not self._voting:
            self._vote_log.append("❌ Initialiser d'abord")
            return
        r = self._voting.tally_results()
        self._vote_log.append(f"{'✅' if r.success else '❌'} {r.message}")
        if r.success and r.data.get("results"):
            self._vote_log.append(f"\n🏆 Gagnant: {r.data['winner']}")
            for c, v in r.data["results"].items():
                self._vote_log.append(f"   {c}: {v} votes")
