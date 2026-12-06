"""Muted, high-contrast palettes for the existing chat interface.

Spacing polish guided by unslop by Damir Sokolovsky, CC BY 4.0.
https://github.com/heydamir/unslop
"""
LIGHT = """
--bg:#F4F7FB;--panel:#FFFFFF;--panel2:#EAF0F7;--zero:#D5DDEA;
--hair:#D5DDEA;--hair2:#A6B5C9;--raise:#FFFFFF;
--text:#0F172A;--muted:#475569;--soft:#52647E;
--accent:#0F766E;--accent-bg:#E3F3F0;--indigo:#0F766E;--indigo-bg:#E3F3F0;
--ok:#216347;--ok-bg:#E7F3EB;--warn:#925716;--bad:#AC3434;
--selected:#0F766E;--selected-text:#FFFFFF;--sent:#E3F3F0;--bit-text:#FFFFFF;
--character:#DB2777;--character-bg:#FBEAF2;
--result-border:#A8DBD3;--result-ink:#94134B;--result-bg:#FCEBF4;--result-value-border:#F5B6D5;
"""
DARK = """
--bg:#0B1220;--panel:#141E33;--panel2:#1C2941;--zero:#2A3855;
--hair:#2A3855;--hair2:#4D6284;--raise:#1C2941;
--text:#E8EEF9;--muted:#9FB0CC;--soft:#A9B9D1;
--accent:#2DD4BF;--accent-bg:#163A3C;--indigo:#2DD4BF;--indigo-bg:#163A3C;
--ok:#9DCDB3;--ok-bg:#1B342C;--warn:#E1BC83;--bad:#EEAAAA;
--selected:#2DD4BF;--selected-text:#0B1220;--sent:#163036;--bit-text:#0B1220;
--character:#F472B6;--character-bg:#34263D;
--result-border:#335E60;--result-ink:#F4B8D5;--result-bg:#352338;--result-value-border:#70445F;
"""

def theme_css(dark=False):
    return '<style>:root {'+(DARK if dark else LIGHT)+'color-scheme:'+('dark' if dark else 'light')+';}' + r'''
    .stApp {background:var(--bg);color:var(--text);color-scheme:SCHEME}
    [data-testid="stHeader"] {background:var(--bg)}
    .block-container {padding:80px 28px 110px;max-width:1500px}
    .st-key-session_header{
      position:sticky;top:3.75rem;z-index:50;background:var(--bg);
      padding:12px 0 10px;border-bottom:1px solid var(--hair);margin-bottom:12px;
    }
    .st-key-session_header [data-testid="stRadio"]{margin-top:4px}
    [data-testid="stChatMessage"] [data-testid="stCode"],
    [data-testid="stChatMessage"] pre{
      background:var(--panel2);color:var(--text);border-radius:10px;
      overflow-wrap:anywhere;white-space:pre-wrap;
    }
    [data-testid="stChatMessage"] code{color:var(--text)!important}
    .hdr {flex-wrap:wrap;gap:6px 16px}.hdr .name{color:var(--text);font-size:1.15rem}
    .section-label{color:var(--text);font-weight:600;font-size:1rem;margin:8px 0}
    [data-testid="stMarkdownContainer"] p,[data-testid="stWidgetLabel"] p,[data-testid="stCaptionContainer"]{color:var(--muted)}
    .status,.grp,.algo-note,.title,.tag{color:var(--soft)}.status.on{color:var(--ok)}
    .hero.small{margin:22px 0 24px}
    .hero .art{background:var(--character-bg)}
    .hero.small .art{width:240px;height:240px;background:var(--character-bg)}
    .hero.small .art img{width:228px}
    .hero .hero-heading,.hero.small .hero-heading{font-size:2.1rem;margin:20px 0 8px;line-height:1.3;font-weight:600;color:var(--text)}
    .hero .hero-heading em{font-style:normal;color:var(--text)}
    .hero.small p{font-size:1.05rem;margin-bottom:20px;line-height:1.6}
    .st-key-chat_tools{background:transparent;border:0;padding:0}
    .st-key-chat_tools [data-testid="stCaptionContainer"] p{margin-bottom:0}
    [data-testid="stPills"] [data-baseweb="button-group"],[data-testid="stPills"] > div{flex-wrap:wrap!important;overflow:visible!important;gap:6px}
    [data-testid="stPills"] button,button:is([kind="pills"],[data-testid="stBaseButton-pills"]),button:is([kind="pillsActive"],[data-testid="stBaseButton-pillsActive"]),
    [data-testid="stSegmentedControl"] button,button:is([kind="segmented_control"],[data-testid="stBaseButton-segmented_control"]),button:is([kind="segmented_controlActive"],[data-testid="stBaseButton-segmented_controlActive"]){
      background:var(--panel2)!important;color:var(--text)!important;border:1px solid var(--hair2)!important;box-shadow:none!important;flex-shrink:0}
    [data-testid="stPills"] button p,[data-testid="stSegmentedControl"] button p,
    button:is([kind="pills"],[data-testid="stBaseButton-pills"]) p,button:is([kind="segmented_control"],[data-testid="stBaseButton-segmented_control"]) p{color:var(--text)!important}
    [data-testid="stPills"] button[aria-pressed="true"],button:is([kind="pillsActive"],[data-testid="stBaseButton-pillsActive"]),
    button:is([kind="segmented_controlActive"],[data-testid="stBaseButton-segmented_controlActive"]),button[data-selected="true"],
    [data-testid="stPills"] button[aria-selected="true"]{
      background:var(--selected)!important;border-color:var(--selected)!important;color:var(--selected-text)!important}
    button:is([kind="pillsActive"],[data-testid="stBaseButton-pillsActive"]) p,button:is([kind="segmented_controlActive"],[data-testid="stBaseButton-segmented_controlActive"]) p,
    [data-testid="stPills"] button[aria-pressed="true"] p,
    [data-testid="stPills"] button[aria-selected="true"] p,button[data-selected="true"] p{color:var(--selected-text)!important}
    .stButton button,[data-testid="stPopover"] button{background:var(--panel);color:var(--text);border-color:var(--hair2)}
    .stButton button:is([kind="primary"],[data-testid="stBaseButton-primary"]){background:var(--selected);color:var(--selected-text);border-color:var(--selected)}
    button:focus-visible,input:focus-visible,textarea:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
    .stButton button:hover,[data-testid="stPills"] button:hover{border-color:var(--accent)!important}
    [data-baseweb="input"],[data-baseweb="input"] input,[data-baseweb="select"] > div,
    [data-baseweb="textarea"],textarea,[data-testid="stPopoverBody"],[data-testid="stExpander"] details,
    [role="listbox"],[role="option"]{background:var(--panel);color:var(--text);border-color:var(--hair2)}
    /* Streamlit paints its pinned composer and its internal flex rows independently. */
    [data-testid="stBottom"], [data-testid="stBottom"] > div,
    [data-testid="stBottomBlockContainer"],
    .stBottom, .stBottom > div {
      background:var(--bg)!important;background-image:none!important;color:var(--text)!important;
    }
    [data-testid="stBottom"]::before,[data-testid="stBottom"]::after{
      background:var(--bg)!important;background-image:none!important;
    }
    [data-testid="stChatInput"] div,
    [data-testid="stChatInput"] [data-baseweb="textarea"],
    [data-testid="stChatInput"] [data-baseweb="base-input"]{
      background-color:transparent!important;color:var(--text)!important;
    }
    [data-testid="stChatInput"] > div{border-color:transparent!important;box-shadow:none!important}
    [data-testid="stChatInputTextArea"], [data-testid="stChatInput"] textarea{
      -webkit-text-fill-color:var(--text)!important;caret-color:var(--accent)!important;
    }
    [data-testid="stChatInputTextArea"]::placeholder,
    [data-testid="stChatInput"] textarea::placeholder{
      color:var(--soft)!important;-webkit-text-fill-color:var(--soft)!important;opacity:1!important;
    }
    [data-testid="stChatInput"]{background:var(--panel)!important;border:2px solid var(--hair2)!important;border-radius:14px;box-shadow:0 3px 12px #0000000A}
    [data-testid="stChatInput"] textarea{background:var(--panel)!important;color:var(--text)!important;min-height:48px;font-size:1rem}
    [data-testid="stChatInput"]:focus-within{border-color:var(--accent)!important}
    [data-testid="stChatInputSubmitButton"]{background:transparent!important;color:var(--accent)!important}
    [data-testid="stChatInputSubmitButton"]:hover{background:var(--accent-bg)!important}
    [data-testid="stChatInputSubmitButton"]:disabled{color:var(--soft)!important;opacity:.6}
    [data-testid="stChatInputSubmitButton"] svg{fill:currentColor}
    [data-testid="stChatInputInstructions"]{color:var(--soft)!important}
    input::placeholder,textarea::placeholder{color:var(--soft)!important;opacity:1}
    [data-testid="stChatMessage"]{background:var(--panel);border:1px solid var(--hair)}
    [data-testid="stChatMessage"]:has(.from-student){background:var(--sent);border-color:var(--hair2)}
    [data-testid="stChatMessage"]:has(.from-student) p,
    [data-testid="stChatMessage"]:has(.from-student) .stButton button{color:var(--text)}
    [data-testid="stChatMessage"]:has(.from-student) .tag,
    [data-testid="stChatMessage"]:has(.from-student) .recv{color:var(--muted)}
    [data-testid="stChatMessage"]:has(.sel){box-shadow:none;border-left:3px solid var(--accent)}
    [data-testid="stChatMessage"] .spy{color:var(--warn)!important}
    .pp.on,.rbar div.on,.amap span.on,.grid span.on,.grid span.src{background:var(--selected);color:var(--selected-text)}
    .bits8 .b.on{color:var(--bit-text)}
    .quote{overflow-wrap:anywhere;padding:10px 14px;background:var(--panel2);border-radius:10px}
    [data-testid="stColumn"]{min-width:0}.cols,.amap{overflow-x:auto;padding-bottom:6px}.cols > *,.amap > *{min-width:22px}
    .algo-card{border-left:2px solid var(--hair2)}
    @media(max-width:900px){.block-container{padding:80px 16px 110px}.stepper{grid-template-columns:repeat(2,minmax(0,1fr))}.bl{flex-basis:80px}.legend{margin-left:0}}
    @media(max-height:750px){.hero.small .art{width:160px;height:160px}.hero.small .art img{width:152px}.hero.small{margin:12px 0}.hero.small .hero-heading{font-size:1.7rem}}
    @media(max-width:480px){.stepper{grid-template-columns:1fr}.hero.small .art{width:144px;height:144px}.hero.small .art img{width:138px}.hero.small .hero-heading{font-size:1.55rem}}

    /* Button labels inherit the button state, never the generic paragraph color. */
    .stApp button p,.stApp button span,
    .stApp button [data-testid="stMarkdownContainer"],
    [data-testid="stPopoverBody"] button p{
      color:inherit!important;-webkit-text-fill-color:currentColor!important;
    }
    .stButton button,[data-testid="stPopover"] > button{
      color:var(--text)!important;font-weight:500;
    }
    .stButton button[data-testid="stBaseButton-primary"],
    .stButton button[kind="primary"]{
      background:var(--selected)!important;color:var(--selected-text)!important;
    }
    .stButton button:disabled{opacity:.65}
    .st4.todo{opacity:1}.st4.todo .ds{color:var(--muted)}
    [data-testid="stBottomBlockContainer"]{
      max-width:1100px!important;padding-top:12px!important;padding-bottom:20px!important;
    }
    [data-testid="stChatInput"]{
      border:1px solid var(--hair2)!important;border-radius:28px!important;
      box-shadow:none!important;overflow:hidden;
    }
    [data-testid="stChatInput"]:focus-within{border-color:var(--hair2)!important;box-shadow:none!important}
    [data-testid="stChatInput"] textarea,
    [data-testid="stChatInput"] textarea:focus,
    [data-testid="stChatInput"] textarea:focus-visible,
    [data-testid="stChatInput"] [data-baseweb="textarea"],
    [data-testid="stChatInput"] [data-baseweb="base-input"]{
      outline:none!important;border:0!important;box-shadow:none!important;
      background:transparent!important;border-radius:0!important;
    }

    /* Full conversation first, then two equally sized independent workspaces. */
    .block-container{max-width:100%;padding-bottom:24px}
    .st-key-full_chat{width:100%;max-width:1000px;margin:0 auto}
    .st-key-conversation_workspace [data-testid="stColumn"]{min-width:0}
    .st-key-message_history{
      height:clamp(220px,calc(100dvh - 420px),1100px)!important;
      overflow-y:auto;border:0!important;border-radius:0!important;
    }
    .st-key-encryption_panel{
      height:calc(100dvh - 235px)!important;min-height:350px;
      overflow-y:auto;padding:0 12px 20px 20px;border-left:1px solid var(--hair)!important;
    }
    .st-key-chat_composer{
      position:sticky;bottom:0;z-index:5;background:var(--bg);
      padding:12px 0 4px;border-top:1px solid var(--hair);
    }
    .st-key-chat_composer [data-testid="stChatInput"]{width:100%}
    .st-key-chat_tools [data-testid="stCaptionContainer"] p{font-size:.83rem;line-height:1.45}
    .st-key-full_chat .hero.small{margin-top:20px;margin-bottom:24px}
    @media(max-width:900px){
      .block-container{padding-bottom:24px}
      .st-key-message_history{height:clamp(220px,calc(100dvh - 440px),650px)!important}
      .st-key-encryption_panel{border-left:0!important;padding:12px 0;height:65dvh!important}
    }

    /* Keep composing visible even when either workspace scrolls. */
    .block-container{padding-bottom:210px}
    .st-key-chat_composer{
      position:fixed;bottom:12px;left:50%;transform:translateX(-50%);
      width:calc(100vw - 56px);max-width:1000px;z-index:40;
      padding:10px 0 0;background:var(--bg);border-top:1px solid var(--hair);
    }
    .st-key-chat_panel .st-key-chat_composer{
      left:28px;transform:none;width:calc((100vw - 56px - 4rem)/2);max-width:none;
    }
    .st-key-message_history{height:clamp(180px,calc(100dvh - 370px),1100px)!important}
    .st-key-encryption_panel{height:calc(100dvh - 190px)!important}
    @media(max-width:900px){
      .block-container{padding-bottom:220px}
      .st-key-chat_composer{width:calc(100vw - 32px)}
      .st-key-chat_panel .st-key-chat_composer{left:16px;width:calc((100vw - 32px - 4rem)/2)}
    }
    @media(max-width:640px){
      .st-key-chat_panel .st-key-chat_composer{left:16px;width:calc(100vw - 32px)}
      .st-key-encryption_panel{height:65dvh!important}
    }

    [class*="st-key-encrypted_reply_"]{
      background:var(--panel);border:1px solid var(--result-border);border-radius:20px;
      padding:24px;box-shadow:0 1px 2px #00000005;margin:8px 0 16px;
      flex:0 0 auto!important;height:auto!important;min-height:min-content;gap:16px;
    }
    .encrypted-result-header{display:flex;align-items:center;gap:12px;margin-bottom:16px}
    .encrypted-result-header img{width:44px;height:44px;border-radius:50%;object-fit:cover;flex-shrink:0}
    .encrypted-result-name{font-weight:600;font-size:1.05rem;line-height:1.3;color:var(--text)}
    .encrypted-result-subtitle{font-size:.95rem;line-height:1.35;color:var(--muted)}
    .encrypted-result-value{
      color:var(--result-ink);background:var(--result-bg);border:1px solid var(--result-value-border);
      border-radius:12px;padding:16px 20px;margin-bottom:16px;font-family:ui-monospace,monospace;
      font-size:1rem;font-weight:600;letter-spacing:.01em;line-height:1.5;
      white-space:pre-wrap;overflow-wrap:anywhere;max-height:240px;overflow:auto;
    }
    [class*="st-key-encrypted_reply_"] .stButton button{
      background:var(--panel)!important;color:var(--accent)!important;
      border:1px solid var(--accent);border-radius:12px;padding:12px 20px;
      min-height:48px;font-size:1rem;font-weight:500;
    }
    [class*="st-key-encrypted_reply_"] .stButton button:hover{background:var(--accent-bg)!important}
    @media(max-width:480px){[class*="st-key-encrypted_reply_"]{padding:16px}.encrypted-result-value{padding:14px}}

    /* Only the history viewport has a fixed height. Its cards never shrink to fit it. */
    .st-key-message_history > div,
    .st-key-message_history > [data-testid="stElementContainer"],
    .st-key-message_history > [data-testid="stLayoutWrapper"]{
      flex-shrink:0!important;
    }
    [data-testid="stChatMessage"]{
      flex:0 0 auto!important;height:auto!important;min-height:min-content;
      align-items:flex-start;padding:16px 20px;margin-bottom:16px;overflow:visible;
    }
    [data-testid="stChatMessageContent"]{
      min-width:0;height:auto!important;overflow-wrap:anywhere;
    }
    [data-testid="stChatMessage"] [data-testid="stVerticalBlock"]{
      height:auto!important;gap:12px;
    }
    [data-testid="stChatMessage"] .recv{
      display:block;margin:4px 0 0;line-height:1.6;
      white-space:pre-wrap;overflow-wrap:anywhere;word-break:normal;
    }
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p{
      white-space:pre-wrap;overflow-wrap:anywhere;margin-bottom:0;
    }
    </style>'''.replace('SCHEME','dark' if dark else 'light')
