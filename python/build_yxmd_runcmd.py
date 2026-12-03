import xml.etree.ElementTree as ET, sys
from xml.sax.saxutils import escape
OUT=sys.argv[1]
csvw=('<FormatSpecificOptions><LineEndStyle>CRLF</LineEndStyle><Delimeter>,</Delimeter><ForceQuotes>False</ForceQuotes>'
      '<HeaderRow>True</HeaderRow><CodePage>65001</CodePage><WriteBOM>False</WriteBOM></FormatSpecificOptions>')
csvr=('<FormatSpecificOptions><HeaderRow>True</HeaderRow><IgnoreErrors>False</IgnoreErrors><AllowShareWrite>False</AllowShareWrite>'
      '<ImportLine>1</ImportLine><FieldLen>254</FieldLen><SingleThreadRead>False</SingleThreadRead><IgnoreQuotes>DoubleQuotes</IgnoreQuotes>'
      '<Delimeter>,</Delimeter><QuoteRecordBreak>False</QuoteRecordBreak><CodePage>65001</CodePage></FormatSpecificOptions>')
ann=lambda t: f'<Annotation DisplayMode="0"><Name /><DefaultAnnotationText /><AnnotationText>{escape(t)}</AnnotationText><Left value="False" /></Annotation>'
RS=r'C:\Program Files\R\R-4.4.1\bin\Rscript.exe'
xml=f'''<?xml version="1.0"?>
<AlteryxDocument yxmdVer="2021.1"><Nodes>
<Node ToolID="100"><GuiSettings Plugin="AlteryxGuiToolkit.TextBox.TextBox"><Position x="30" y="10" width="560" height="80" /></GuiSettings><Properties><Configuration><Text>{escape("GERAR A POPULAÇÃO DE UM NOVO ANO (pop_bairro_idade_raca_AAAA.csv)" + chr(10) + "1. Edite ANO, TOTAL e FONTE na ferramenta 1." + chr(10) + "2. Na ferramenta 2 (Run Command), confira o caminho do Rscript.exe da sua máquina (uma vez só)." + chr(10) + "3. Rode (Ctrl+R). O arquivo sai em .\\saida\; a janela 3 mostra a população por DS e o total.")}</Text><Font name="Arial" size="9" style="0" /><TextColor name="Black" /><FillColor r="255" g="242" b="204" /><Shape shape="0" /><Justification Justification="4" /></Configuration><Annotation DisplayMode="0"><Name /><DefaultAnnotationText /><Left value="False" /></Annotation></Properties></Node>
<Node ToolID="1"><GuiSettings Plugin="AlteryxBasePluginsGui.TextInput.TextInput"><Position x="54" y="138" /></GuiSettings><Properties><Configuration><NumRows value="1" /><Fields><Field name="ANO" /><Field name="TOTAL" /><Field name="FONTE" /></Fields><Data><r><c>2027</c><c>2550000</c><c>IBGE</c></r></Data></Configuration>{ann("EDITE AQUI: ano, total e fonte")}</Properties><EngineSettings EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxTextInput" /></Node>
<Node ToolID="2"><GuiSettings Plugin="AlteryxBasePluginsGui.RunCommand.RunCommand"><Position x="222" y="138" /></GuiSettings><Properties><Configuration>
<WriteSource><Configuration><File MaxRecords="" FileFormat="0">.\\parametros.csv</File><Passwords />{csvw}<MultiFile value="False" /></Configuration></WriteSource>
<ReadResults><Configuration><Passwords /><File OutputFileName="" RecordLimit="" SearchSubDirs="False" FileFormat="0">.\\saida\\resumo_ultimo_ano.csv</File>{csvr}</Configuration></ReadResults>
<Command>{escape(RS)}</Command><CommandArguments>gerar_pop_ano.R</CommandArguments><WorkingDirectory>.\\</WorkingDirectory>
<RunSilent value="True" /><RunMinimized value="False" /><TimeOut value="0" />
</Configuration>{ann("Grava parametros.csv, roda o R e lê o resumo. Ajuste o caminho do Rscript.exe")}</Properties><EngineSettings EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxRunCommand" /></Node>
<Node ToolID="3"><GuiSettings Plugin="AlteryxBasePluginsGui.BrowseV2.BrowseV2"><Position x="390" y="138" /></GuiSettings><Properties><Configuration><TempFile></TempFile><TempFileDataProfiling /><Layout><ViewMode>Single</ViewMode><ViewSize value="100" /><View1><DefaultTab>Profile</DefaultTab><Hints><Table /></Hints></View1><View2 /></Layout></Configuration>{ann("População por DS e total (DS 99)")}</Properties><EngineSettings EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxBrowseV2" /></Node>
</Nodes><Connections>
<Connection><Origin ToolID="1" Connection="Output" /><Destination ToolID="2" Connection="Input" /></Connection>
<Connection><Origin ToolID="2" Connection="Output" /><Destination ToolID="3" Connection="Input" /></Connection>
</Connections><Properties><Memory default="True" /><GlobalRecordLimit value="0" /><TempFiles default="True" /><Annotation on="True" includeToolName="False" /><ConvErrorLimit value="10" /><ConvErrorLimit_Stop value="False" /><CancelOnError value="True" /><DisableBrowse value="False" /><EnablePerformanceProfiling value="False" /><DisableAllOutput value="False" /><ShowAllMacroMessages value="False" /><ShowConnectionStatusIsOn value="True" /><ShowConnectionStatusOnlyWhenRunning value="True" /><ZoomLevel value="0" /><LayoutType>Horizontal</LayoutType><MetaInfo><NameIsFileName value="True" /><Name>gerar_pop_ano</Name><Description>Gera pop_bairro_idade_raca_AAAA.csv para um novo ano chamando gerar_pop_ano.R.</Description><RootToolName /><ToolVersion /><ToolInDb value="False" /><CategoryName /><SearchTags /><Author>SDSS/SMS Salvador</Author><Company /><Copyright /><DescriptionLink actual="" displayed="" /><Example><Description /><File /></Example></MetaInfo><Events><Enabled value="True" /></Events></Properties></AlteryxDocument>
'''
ET.fromstring(xml.split('\n',1)[1]); open(OUT,'w',encoding='utf-8').write(xml); print('ok')
