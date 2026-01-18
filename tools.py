from email.mime import message
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import logging
import os
import smtplib
from typing import Optional
from livekit.agents import function_tool, RunContext
import requests
from langchain_community.tools import DuckDuckGoSearchRun

@function_tool()
async def get_weather(
    context: RunContext, #type: ignore
    city: str) -> str:
    """
    Retrieve the current weather conditions and forecasts for a 
    specific city. Use this whenever the user asks about weather.
    """
    try:
        logging.info(f"Jarvis sta controllando il meteo per: {city}")
        
        # Corretto l'URL aggiungendo lo slash / prima della città
        # format=3 restituisce una riga semplice tipo: "Rome: ☀️ +15°C"
        response = requests.get(f"https://wttr.in/{city}?format=3")
        
        if response.status_code == 200:
            weather_data = response.text.strip()
            logging.info(f"Meteo trovato per {city}: {weather_data}")
            return f"Il meteo a {city} è: {weather_data}"
        else:
            logging.error(f"Errore wttr.in per {city}: {response.status_code}")
            return f"Purtroppo non riesco a trovare informazioni meteo per {city} al momento."

    except Exception as e:
        logging.error(f"Errore durante il recupero del meteo per {city}: {e}")
        return f"Ho avuto un problema tecnico nel consultare il bollettino meteo di {city}."

@function_tool()
async def search_web(
    context: RunContext,  # type: ignore
    query: str
) -> str:
    """
    Search the internet for real-time information, 2025/2026 news, 
    current events, live sports scores, or any facts outside your 
    internal knowledge. Use this for anything happening right now.
    """
    try:
        logging.info(f"Jarvis sta cercando sul web: {query}")
        
        # Inizializziamo il tool correttamente
        search = DuckDuckGoSearchRun()
        results = search.run(query)
        
        if not results:
            return f"Ho cercato '{query}', ma non ho trovato risultati pertinenti al momento."

        logging.info(f"Risultati trovati per '{query}': {results[:100]}...") # Logghiamo solo l'inizio
        return f"Ecco cosa ho trovato sul web per '{query}': {results}"

    except Exception as e:
        logging.error(f"Errore durante la ricerca web per '{query}': {e}")
        return f"Scusami, ho avuto un problema tecnico mentre cercavo informazioni su '{query}'. Riprova tra un istante."
    
@function_tool()
async def send_email(
    context: RunContext, # type: ignore
    to_email: str,
    subject: str,
    message: str,
    cc_email: Optional[str] = None
) -> str:
    """
    Send an email through Gmail's SMTP. Use this when the user wants to send 
    reports, workout summaries, or notes via email.
    """
    try:
        logging.info(f"Jarvis sta preparando l'email per: {to_email}")
        
        smtp_server = "smtp.gmail.com"
        smtp_port = 587

        # Recupera le credenziali dal file .env
        gmail_user = os.getenv("GMAIL_USER")
        gmail_password = os.getenv("GMAIL_PASSWORD")
        
        if not gmail_user or not gmail_password:
            logging.error("Credenziali GMAIL non trovate nel file .env")
            return "Le mie credenziali email non sono configurate. Controlla il file .env."
        
        msg = MIMEMultipart()
        msg["From"] = gmail_user
        msg["To"] = to_email
        msg["Subject"] = subject

        recipients = [to_email]
        if cc_email:
            msg["Cc"] = cc_email
            recipients.append(cc_email)
            
        msg.attach(MIMEText(message, "plain"))
        
        # Connessione al server SMTP
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(gmail_user, gmail_password)
        
        text = msg.as_string()
        server.sendmail(gmail_user, recipients, text)
        server.quit()

        logging.info(f"Email inviata con successo a {to_email}")
        return f"Email inviata correttamente a {to_email}. Oggetto: {subject}." 

    except smtplib.SMTPAuthenticationError:
        logging.error("Autenticazione Gmail fallita (Password per le App?)")
        return "Non sono riuscito ad accedere a Gmail. Assicurati di usare una 'Password per le App'."
    except Exception as e:
        logging.error(f"Errore durante l'invio dell'email: {e}")
        return f"Scusami, si è verificato un errore nell'invio dell'email: {str(e)}"
  
@function_tool()
async def save_to_file(
    context: RunContext, # type: ignore
    filename: str,
    content: str
) -> str:
    """
    Saves text content to a file on the local computer. 
    Use this when the user wants to save notes, workout plans, or recipes.

    Args:
        filename: The name of the file (e.g., 'allenamento.txt').
        content: The text content to write inside the file.
    """
    try:
        # Percorso Desktop (funziona su Windows)
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        folder_path = os.path.join(desktop, "Jarvis_Notes")
        
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)

        file_path = os.path.join(folder_path, filename)

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

        logging.info(f"File salvato: {file_path}")
        return f"Operazione completata. Ho salvato il file '{filename}' sul tuo Desktop nella cartella Jarvis_Notes."

    except Exception as e:
        logging.error(f"Errore salvataggio: {e}")
        return f"Errore tecnico: non ho potuto salvare il file."