winget install --id GitHub.cli
gh auth login -h github.com -p https -w
gh auth setup-git

$dest = 'C:\SourceCodeJason'
@(
  'jason6814/GNMIS',
  'Jeffrey-JIA-2050/Subscriber',
  'jason6814/DipsApi',
  'Jeffrey-JIA-2050/FTPUtils',
  'Jeffrey-JIA-2050/PRwebservice',
  'Jeffrey-JIA-2050/PRUtils',
  'Jeffrey-JIA-2050/WebFeed_JavaFX',
  'Jeffrey-JIA-2050/gnmis_webfeed',
  'Jeffrey-JIA-2046/ISD-GNMIS-Migration'
) | ForEach-Object {
  gh repo clone $_ (Join-Path $dest ($_ -split '/')[1])
}
