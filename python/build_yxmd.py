# Gera alteryx/atualizar_populacao.yxmd (fluxo Alteryx que reproduz R/04 e R/05 para um ano)
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape
import sys
OUT = sys.argv[1]

nodes, conns = [], []
def node(tid, plugin, engine, x, y, config, note='', dll='AlteryxBasePluginsEngine.dll'):
    eng = f'<EngineSettings EngineDll="{dll}" EngineDllEntryPoint="{engine}" />' if engine else ''
    ann = (f'<Annotation DisplayMode="0"><Name /><DefaultAnnotationText /><AnnotationText>{escape(note)}</AnnotationText><Left value="False" /></Annotation>'
           if note else '<Annotation DisplayMode="0"><Name /><DefaultAnnotationText /><Left value="False" /></Annotation>')
    nodes.append(f'<Node ToolID="{tid}"><GuiSettings Plugin="{plugin}"><Position x="{x}" y="{y}" /></GuiSettings>'
                 f'<Properties><Configuration>{config}</Configuration>{ann}</Properties>{eng}</Node>')
def conn(a, b, oa='Output', ib='Input', name=None):
    nm = f' name="{name}"' if name else ''
    conns.append(f'<Connection{nm}><Origin ToolID="{a}" Connection="{oa}" /><Destination ToolID="{b}" Connection="{ib}" /></Connection>')

def text_input(tid, x, y, fields, row, note):
    f = ''.join(f'<Field name="{c}" />' for c in fields)
    r = ''.join(f'<c>{escape(str(v))}</c>' for v in row)
    node(tid, 'AlteryxBasePluginsGui.TextInput.TextInput', 'AlteryxTextInput', x, y,
         f'<NumRows value="1" /><Fields>{f}</Fields><Data><r>{r}</r></Data>', note)
def csv_in(tid, x, y, path, note):
    node(tid, 'AlteryxBasePluginsGui.DbFileInput.DbFileInput', 'AlteryxDbFileInput', x, y,
         f'<Passwords /><File OutputFileName="" RecordLimit="" SearchSubDirs="False" FileFormat="0">{path}</File>'
         '<FormatSpecificOptions><HeaderRow>True</HeaderRow><IgnoreErrors>False</IgnoreErrors><AllowShareWrite>False</AllowShareWrite>'
         '<ImportLine>1</ImportLine><FieldLen>254</FieldLen><SingleThreadRead>False</SingleThreadRead><IgnoreQuotes>DoubleQuotes</IgnoreQuotes>'
         '<Delimeter>,</Delimeter><QuoteRecordBreak>False</QuoteRecordBreak><CodePage>65001</CodePage></FormatSpecificOptions>', note)
def csv_out(tid, x, y, path, note):
    node(tid, 'AlteryxBasePluginsGui.DbFileOutput.DbFileOutput', 'AlteryxDbFileOutput', x, y,
         f'<File MaxRecords="" FileFormat="0">{path}</File><Passwords />'
         '<FormatSpecificOptions><LineEndStyle>CRLF</LineEndStyle><Delimeter>,</Delimeter><ForceQuotes>False</ForceQuotes>'
         '<HeaderRow>True</HeaderRow><CodePage>65001</CodePage><WriteBOM>True</WriteBOM></FormatSpecificOptions><MultiFile value="False" />', note)
TYP = {'I': ('Int32', 4), 'D': ('Double', 8), 'S': ('V_WString', 254)}
def select(tid, x, y, fields, keep_unknown=True, note=''):
    s = ''
    for f, t in fields:
        if t is None: s += f'<SelectField field="{f}" selected="False" />'
        else:
            ty, sz = TYP[t]; s += f'<SelectField field="{f}" selected="True" type="{ty}" size="{sz}" />'
    s += f'<SelectField field="*Unknown" selected="{"True" if keep_unknown else "False"}" />'
    node(tid, 'AlteryxBasePluginsGui.AlteryxSelect.AlteryxSelect', 'AlteryxSelect', x, y,
         f'<OrderChanged value="False" /><CommaDecimal value="False" /><SelectFields>{s}</SelectFields>', note)
def formula(tid, x, y, items, note=''):
    s = ''
    for f, expr, t in items:
        ty, sz = TYP[t]; s += f'<FormulaField expression="{escape(expr, {chr(34): "&quot;"})}" field="{f}" size="{sz}" type="{ty}" />'
    node(tid, 'AlteryxBasePluginsGui.Formula.Formula', 'AlteryxFormula', x, y, f'<FormulaFields>{s}</FormulaFields>', note)
def summarize(tid, x, y, groups, aggs, note=''):
    s = ''.join(f'<SummarizeField field="{g}" action="GroupBy" rename="{g}" />' for g in groups)
    s += ''.join(f'<SummarizeField field="{f}" action="{a}" rename="{r}" />' for f, a, r in aggs)
    node(tid, 'AlteryxSpatialPluginsGui.Summarize.Summarize', 'AlteryxSummarize', x, y,
         f'<SummarizeFields>{s}</SummarizeFields>', note, dll='AlteryxSpatialPluginsEngine.dll')
def join(tid, x, y, keys, drop_right=(), note=''):
    l = ''.join(f'<Field field="{k}" />' for k in keys)
    sel = ''.join(f'<SelectField field="Right_{k}" selected="False" />' for k in keys)
    sel += ''.join(f'<SelectField field="{f}" selected="False" />' for f in drop_right)
    node(tid, 'AlteryxBasePluginsGui.Join.Join', 'AlteryxJoin', x, y,
         f'<JoinInfo connection="Left">{l}</JoinInfo><JoinInfo connection="Right">{l}</JoinInfo>'
         f'<SelectConfiguration><Configuration outputConnection="Join"><OrderChanged value="False" /><CommaDecimal value="False" />'
         f'<SelectFields>{sel}<SelectField field="*Unknown" selected="True" /></SelectFields></Configuration></SelectConfiguration>'
         .replace('<JoinInfo connection="Left">', '<JoinInfo connection="Left">', 1), note)
    # atributo joinByRecordPos
    nodes[-1] = nodes[-1].replace('<Configuration><JoinInfo', '<Configuration joinByRecordPos="False"><JoinInfo', 1)
def append(tid, x, y, drop=(), note=''):
    sel = ''.join(f'<SelectField field="{f}" selected="False" />' for f in drop)
    node(tid, 'AlteryxBasePluginsGui.AppendFields.AppendFields', 'AlteryxAppendFields', x, y,
         f'<CartesianMode>Allow</CartesianMode><OrderChanged value="False" /><CommaDecimal value="False" />'
         f'<SelectFields>{sel}<SelectField field="*Unknown" selected="True" /></SelectFields>', note)
def sort(tid, x, y, fields, note=''):
    s = ''.join(f'<Field field="{f}" order="{"Descending" if d else "Ascending"}" />' for f, d in fields)
    node(tid, 'AlteryxBasePluginsGui.Sort.Sort', 'AlteryxSort', x, y, f'<SortInfo locale="0">{s}</SortInfo>', note)
def recid(tid, x, y, note=''):
    node(tid, 'AlteryxBasePluginsGui.RecordID.RecordID', 'AlteryxRecordID', x, y,
         '<FieldName>RID</FieldName><StartValue>1</StartValue><FieldType>Int32</FieldType><FieldSize>4</FieldSize><Position>0</Position>', note)
def union(tid, x, y, note=''):
    node(tid, 'AlteryxBasePluginsGui.Union.Union', 'AlteryxUnion', x, y,
         '<ByName_ErrorMode>Warning</ByName_ErrorMode><ByName_OutputMode>All</ByName_OutputMode><Mode>ByName</Mode><SetOutputOrder value="False" />', note)
def browse(tid, x, y, note=''):
    node(tid, 'AlteryxBasePluginsGui.BrowseV2.BrowseV2', 'AlteryxBrowseV2', x, y,
         '<TempFile></TempFile><TempFileDataProfiling /><Layout><ViewMode>Single</ViewMode><ViewSize value="100" /><View1><DefaultTab>Profile</DefaultTab><Hints><Table /></Hints></View1><View2 /></Layout>', note)
def textbox(tid, x, y, w, h, text):
    nodes.append(f'<Node ToolID="{tid}"><GuiSettings Plugin="AlteryxGuiToolkit.TextBox.TextBox"><Position x="{x}" y="{y}" width="{w}" height="{h}" /></GuiSettings>'
                 f'<Properties><Configuration><Text>{escape(text)}</Text><Font name="Arial" size="9" style="0" /><TextColor name="Black" />'
                 '<FillColor r="255" g="242" b="204" /><Shape shape="0" /><Justification Justification="4" /></Configuration>'
                 '<Annotation DisplayMode="0"><Name /><DefaultAnnotationText /><Left value="False" /></Annotation></Properties></Node>')

K4 = ['DS', 'SEXO', 'FXET', 'RACA']; K3 = ['DS', 'SEXO', 'FXET']
# ---------------- parâmetros
textbox(100, 30, 10, 520, 70,
        'ATUALIZAÇÃO ANUAL DA POPULAÇÃO DE SALVADOR\nEdite SOMENTE a ferramenta 1 (ANO, TOTAL, FONTE) e rode o fluxo (Ctrl+R).\n'
        'Saídas em .\\saida\\ : tabela do TabNet (DS, PB, bairro, sexo, faixa, raça), série por Prefeitura-Bairro e DS × idade simples.\n'
        'Coeficientes em .\\coeficientes\\ (gerados por R/08_coeficientes_alteryx.R; valem para 2023–2040).')
text_input(1, 54, 120, ['ANO', 'TOTAL', 'FONTE'], [2027, 2550000, 'IBGE'], 'EDITE AQUI: ano, total e fonte')
select(2, 162, 120, [('ANO', 'I'), ('TOTAL', 'D'), ('FONTE', 'S')], note='Tipos dos parâmetros')
# ---------------- 1. células DS × sexo × faixa × raça
csv_in(3, 54, 240, r'.\coeficientes\coef_ds_celula.csv', 'Participação de cada célula do DS no total do ano')
select(4, 162, 240, [('ANO', 'I'), ('DS', 'I'), ('SEXO', 'I'), ('FXET', 'I'), ('RACA', 'I'), ('ORDEM', 'I'), ('S', 'D')])
join(5, 270, 240, ['ANO'], note='Filtra o ano e traz o TOTAL'); conn(4, 5, ib='Left'); conn(2, 5, ib='Right'); conn(3, 4); conn(1, 2)
formula(6, 378, 240, [('T', 'Round([TOTAL],1)', 'D'), ('EXP', '[S]*[T]', 'D'), ('FL', 'FLOOR([EXP])', 'D'), ('FR', '[EXP]-[FL]', 'D')],
        'Valor esperado, parte inteira e resto'); conn(5, 6, oa='Join')
summarize(7, 486, 300, [], [('FL', 'Sum', 'SOMA_FL')], 'Soma das partes inteiras'); conn(6, 7)
append(8, 594, 240, note='Junta a soma a cada célula'); conn(6, 8, ib='Targets'); conn(7, 8, ib='Source')
formula(9, 702, 240, [('FALTA', '[T]-[SOMA_FL]', 'D')], 'Quantas células recebem +1'); conn(8, 9)
sort(10, 810, 240, [('FR', True), ('ORDEM', False)], 'Maior resto primeiro (desempate pela ordem)'); conn(9, 10)
recid(11, 918, 240, 'Posição'); conn(10, 11)
formula(12, 1026, 240, [('XD', '[FL]+IIF([RID]<=[FALTA],1,0)', 'D')], 'População da célula do DS (maior resto)'); conn(11, 12)
select(13, 1134, 240, [('ANO', 'I'), ('DS', 'I'), ('SEXO', 'I'), ('FXET', 'I'), ('RACA', 'I'), ('XD', 'D')], keep_unknown=False); conn(12, 13)
# ---------------- 2. repartição entre bairros × DS
csv_in(14, 54, 420, r'.\coeficientes\coef_unidade.csv', 'Proporção de 2022 de cada bairro na célula do DS')
select(15, 162, 420, [('DS', 'I'), ('SEXO', 'I'), ('FXET', 'I'), ('RACA', 'I'), ('UNIDADE', 'I'), ('COD_BAIRRO', 'I'), ('COD_PB', 'I'), ('SH', 'D')]); conn(14, 15)
join(16, 1242, 420, K4, note='Traz a população da célula do DS'); conn(15, 16, ib='Left'); conn(13, 16, ib='Right')
formula(17, 1350, 420, [('X', '[XD]*[SH]', 'D'), ('FL', 'FLOOR([X]+0.000000001)', 'D'), ('FR', '[X]-[FL]', 'D')], 'Esperado por bairro'); conn(16, 17, oa='Join')
summarize(18, 1350, 520, K4, [('FL', 'Sum', 'SOMA_FL')], 'Soma por célula do DS'); conn(17, 18)
join(19, 1458, 420, K4); conn(17, 19, ib='Left'); conn(18, 19, ib='Right')
formula(20, 1566, 420, [('FALTA', '[XD]-[SOMA_FL]', 'D')]); conn(19, 20, oa='Join')
sort(21, 1674, 420, [('DS', False), ('SEXO', False), ('FXET', False), ('RACA', False), ('FR', True), ('UNIDADE', False)],
     'Maior resto dentro da célula do DS (desempate pela unidade)'); conn(20, 21)
recid(22, 1782, 420); conn(21, 22)
summarize(23, 1782, 520, K4, [('RID', 'Min', 'MIN_RID')]); conn(22, 23)
join(24, 1890, 420, K4); conn(22, 24, ib='Left'); conn(23, 24, ib='Right')
formula(25, 1998, 420, [('POS', '[RID]-[MIN_RID]+1', 'D'), ('FREQ', '[FL]+IIF([POS]<=[FALTA],1,0)', 'I')], 'População por bairro × DS'); conn(24, 25, oa='Join')
select(26, 2106, 420, [('ANO', 'I'), ('DS', 'I'), ('COD_PB', 'I'), ('COD_BAIRRO', 'I'), ('FXET', 'I'), ('SEXO', 'I'), ('RACA', 'I'), ('FREQ', 'I')], keep_unknown=False); conn(25, 26)
# ---------------- bairros sem população (FREQ = 0)
csv_in(27, 54, 620, r'.\coeficientes\bairros_sem_populacao.csv', 'Bairros oficiais sem moradores (Aeroporto)')
select(28, 162, 620, [('DS', 'I'), ('COD_PB', 'I'), ('COD_BAIRRO', 'I'), ('FXET', 'I'), ('SEXO', 'I'), ('RACA', 'I')]); conn(27, 28)
append(29, 1998, 620, drop=('TOTAL', 'FONTE')); conn(28, 29, ib='Targets'); conn(2, 29, ib='Source')
formula(30, 2106, 620, [('FREQ', '0', 'I')]); conn(29, 30)
union(31, 2214, 480, 'Junta bairros com e sem população'); conn(26, 31, name='#1'); conn(30, 31, name='#2')
select(32, 2322, 480, [('ANO', 'I'), ('DS', 'I'), ('COD_PB', 'I'), ('COD_BAIRRO', 'I'), ('FXET', 'I'), ('SEXO', 'I'), ('RACA', 'I'), ('FREQ', 'I')], keep_unknown=False); conn(31, 32)
sort(33, 2430, 480, [('ANO', False), ('DS', False), ('COD_BAIRRO', False), ('SEXO', False), ('FXET', False), ('RACA', False)]); conn(32, 33)
csv_out(34, 2538, 480, r'.\saida\populacao_bairro_ds_ano.csv', 'TABNET: ANO | DS | COD_PB | COD_BAIRRO | FXET | SEXO | RACA | FREQ'); conn(33, 34)
summarize(35, 2430, 600, ['ANO', 'COD_PB', 'FXET', 'SEXO', 'RACA'], [('FREQ', 'Sum', 'FREQ')], 'Série por Prefeitura-Bairro'); conn(32, 35)
csv_out(36, 2538, 600, r'.\saida\populacao_prefeitura_bairro_ano.csv', 'ANO | COD_PB | FXET | SEXO | RACA | FREQ'); conn(35, 36)
# ---------------- 3. DS × sexo × idade simples
summarize(37, 2214, 780, K3, [('FREQ', 'Sum', 'TOT_F')], 'População da faixa por DS × sexo'); conn(26, 37)
csv_in(38, 54, 780, r'.\coeficientes\coef_idade.csv', 'Proporção de cada idade dentro da faixa')
select(39, 162, 780, [('ANO', 'I'), ('DS', 'I'), ('SEXO', 'I'), ('FXET', 'I'), ('IDADE', 'I'), ('Q', 'D')]); conn(38, 39)
join(40, 270, 780, ['ANO'], drop_right=('TOTAL', 'FONTE'), note='Filtra o ano'); conn(39, 40, ib='Left'); conn(2, 40, ib='Right')
join(41, 2322, 780, K3); conn(40, 41, oa='Join', ib='Left'); conn(37, 41, ib='Right')
formula(42, 2430, 780, [('X', '[Q]*[TOT_F]', 'D'), ('FL', 'FLOOR([X])', 'D'), ('FR', '[X]-[FL]', 'D')]); conn(41, 42, oa='Join')
summarize(43, 2430, 880, K3, [('FL', 'Sum', 'SOMA_FL')]); conn(42, 43)
join(44, 2538, 780, K3); conn(42, 44, ib='Left'); conn(43, 44, ib='Right')
formula(45, 2646, 780, [('FALTA', '[TOT_F]-[SOMA_FL]', 'D')]); conn(44, 45, oa='Join')
sort(46, 2754, 780, [('DS', False), ('SEXO', False), ('FXET', False), ('FR', True), ('IDADE', False)], 'Maior resto dentro da faixa'); conn(45, 46)
recid(47, 2862, 780); conn(46, 47)
summarize(48, 2862, 880, K3, [('RID', 'Min', 'MIN_RID')]); conn(47, 48)
join(49, 2970, 780, K3); conn(47, 49, ib='Left'); conn(48, 49, ib='Right')
formula(50, 3078, 780, [('POS', '[RID]-[MIN_RID]+1', 'D'), ('FREQ', '[FL]+IIF([POS]<=[FALTA],1,0)', 'I')]); conn(49, 50, oa='Join')
select(51, 3186, 780, [('ANO', 'I'), ('DS', 'I'), ('SEXO', 'I'), ('IDADE', 'I'), ('FXET', 'I'), ('FREQ', 'I')], keep_unknown=False); conn(50, 51)
sort(52, 3294, 780, [('ANO', False), ('DS', False), ('SEXO', False), ('IDADE', False)]); conn(51, 52)
csv_out(53, 3402, 780, r'.\saida\populacao_ds_sexo_idade_ano.csv', 'ANO | DS | SEXO | IDADE | FXET | FREQ'); conn(52, 53)
# ---------------- conferência
summarize(54, 2430, 360, [], [('FREQ', 'Sum', 'SOMA')], 'Soma do ano'); conn(32, 54)
append(55, 2538, 360, note='Compara com o TOTAL'); conn(54, 55, ib='Targets'); conn(2, 55, ib='Source')
formula(56, 2646, 360, [('CONFERE', 'IIF([SOMA]=Round([TOTAL],1),"OK: soma = total","ERRO: soma diferente do total")', 'S')]); conn(55, 56)
browse(57, 2754, 360, 'Conferência'); conn(56, 57)

props = ('<Properties><Memory default="True" /><GlobalRecordLimit value="0" /><TempFiles default="True" /><Annotation on="True" includeToolName="False" />'
         '<ConvErrorLimit value="10" /><ConvErrorLimit_Stop value="False" /><CancelOnError value="True" /><DisableBrowse value="False" />'
         '<EnablePerformanceProfiling value="False" /><DisableAllOutput value="False" /><ShowAllMacroMessages value="False" />'
         '<ShowConnectionStatusIsOn value="True" /><ShowConnectionStatusOnlyWhenRunning value="True" /><ZoomLevel value="0" /><LayoutType>Horizontal</LayoutType>'
         '<MetaInfo><NameIsFileName value="True" /><Name>atualizar_populacao</Name><Description>Atualiza a população de Salvador (DS, Prefeitura-Bairro, bairro, sexo, faixa, idade simples, raça/cor) a partir do total do ano.</Description>'
         '<RootToolName /><ToolVersion /><ToolInDb value="False" /><CategoryName /><SearchTags /><Author>SDSS/SMS Salvador</Author><Company /><Copyright />'
         '<DescriptionLink actual="" displayed="" /><Example><Description /><File /></Example></MetaInfo><Events><Enabled value="True" /></Events></Properties>')
xml = f'<?xml version="1.0"?>\n<AlteryxDocument yxmdVer="2021.1"><Nodes>{"".join(nodes)}</Nodes><Connections>{"".join(conns)}</Connections>{props}</AlteryxDocument>\n'
ET.fromstring(xml.split('\n', 1)[1])   # bem formado
open(OUT, 'w', encoding='utf-8').write(xml)
ids = {int(n.split('"')[1]) for n in nodes}
for c in conns:
    import re
    a, b = map(int, re.findall(r'ToolID="(\d+)"', c)); assert a in ids and b in ids, c
print(len(nodes), 'ferramentas,', len(conns), 'conexões')
