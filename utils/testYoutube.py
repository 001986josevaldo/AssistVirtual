
# Arquivo: testYoutube.py

import os
import shutil
import webbrowser

class Navegador:
    """
    Classe de utilidades para interagir com navegadores web.
    """
    @staticmethod
    def open_in_chrome(url: str) -> bool:
        """
        Abrir uma URL em um navegador baseado em Chromium (Chrome, Brave, Edge, etc.) no Linux.
        
        A função procura por navegadores instalados e usa o primeiro que encontrar.
        Inclui um fallback para a versão Flatpak do Google Chrome.

        Args:
            url (str): A URL a ser aberta.

        Returns:
            bool: True se um navegador foi encontrado e o comando para abrir foi enviado, False caso contrário.
        """
        # Lista de executáveis de navegadores, do mais comum ao menos comum
        candidates = [
            "google-chrome-stable",
            "google-chrome",
            "chromium-browser",
            "chromium",
            "brave-browser",
            "microsoft-edge"
        ]

        for exe in candidates:
            path = shutil.which(exe)
            if path:
                try:
                    # Usa o módulo webbrowser para abrir a URL no navegador encontrado
                    webbrowser.get(f"{path} %s").open(url, new=2)
                    return True
                except webbrowser.Error:
                    # Se houver um erro ao registrar o navegador, tenta o próximo
                    continue

        # Fallback para o Google Chrome instalado via Flatpak
        if shutil.which("flatpak"):
            # O '&' no final executa o comando em segundo plano para não travar o script
            comando = f'flatpak run com.google.Chrome --new-window "{url}" &'
            os.system(comando)
            return True

        # Se nenhum navegador foi encontrado
        return False