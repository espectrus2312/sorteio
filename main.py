import discord
import random
import re
import os
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

# Configuração de intenções (Intents) do Discord
# O bot precisa ler o conteúdo das mensagens (message_content) para funcionar
intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f'Bot conectado como {client.user}')
    print('Pronto para realizar sorteios!')

@client.event
async def on_message(message):
    # Ignora mensagens do próprio bot
    if message.author == client.user:
        return

    # Verifica se a mensagem começa com o comando /sorteio
    if message.content.startswith('/sorteio'):
        content = message.content.strip()
        lines = content.split('\n')
        
        # 1. Extrair o número de ganhadores do formato (N) na primeira linha
        match_ganhadores = re.search(r'\((\d+)\)', lines[0])
        
        if not match_ganhadores:
            await message.channel.send('❌ Erro: Formato inválido! Use `/sorteio (N)` onde N é o número de ganhadores.')
            return
        
        num_ganhadores = int(match_ganhadores.group(1))
        
        if num_ganhadores <= 0:
            await message.channel.send('❌ Erro: O número de ganhadores deve ser maior que zero.')
            return

        # 2. Extrair os nomes dos participantes
        participantes = []
        
        all_text = " ".join(lines)
        text_without_command = all_text.replace(f'/sorteio ({num_ganhadores})', '', 1).strip()
        
        # Encontra todos os padrões /Nome
        nomes_encontrados = re.findall(r'/([^\s/]+)', text_without_command)
        
        # Limpeza e remoção de duplicatas
        for nome in nomes_encontrados:
            nome = nome.strip()
            if nome and nome not in participantes:
                participantes.append(nome)

        # 3. Validações da lista de participantes
        if not participantes:
            await message.channel.send('❌ Erro: Nenhum participante encontrado! Liste os nomes começando com `/`. Exemplo: `/João /Maria`.')
            return
        
        if len(participantes) > 100:
            participantes = participantes[:100]
            await message.channel.send('⚠️ Aviso: Limite de 100 participantes atingido. Apenas os primeiros 100 serão considerados.')

        if num_ganhadores > len(participantes):
            await message.channel.send(f'❌ Erro: Você pediu {num_ganhadores} ganhadores, mas só existem {len(participantes)} participantes na lista.')
            return

        # 4. Realizar o sorteio
        vencedores = random.sample(participantes, num_ganhadores)

        # 5. Criar e enviar o resultado
        embed = discord.Embed(
            title="🎉 RESULTADO DO SORTEIO 🎉",
            description=f"Sorteio realizado com sucesso entre **{len(participantes)}** participantes!",
            color=discord.Color.gold()
        )
        
        lista_vencedores = "\n".join([f"**{i+1}.** {venc}" for i, venc in enumerate(vencedores)])
        embed.add_field(name=f"🏆 {'Ganhador' if num_ganhadores == 1 else 'Ganhadores'}:", value=lista_vencedores, inline=False)
        
        embed.set_footer(text=f"Sorteado por {message.author.display_name}", icon_url=message.author.display_avatar.url if message.author.display_avatar else None)
        
        await message.channel.send(embed=embed)

# Inicia o bot
if TOKEN:
    client.run(TOKEN)
else:
    print("ERRO: Token do bot não encontrado!")