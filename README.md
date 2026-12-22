$m2root = 'C:\Users\gnmis\Documents\GitHub\.dips-m2'
$m2 = "$m2root\repository"

New-Item -ItemType Directory -Force -Path $m2root | Out-Null
Expand-Archive -LiteralPath .\repository.zip -DestinationPath $m2root -Force

Test-Path "$m2\com\alibaba\druid-spring-boot-4-starter\1.2.28-SNAPSHOT\druid-spring-boot-4-starter-1.2.28-SNAPSHOT.jar"
Test-Path "$m2\javaxt\javaxt-core\2.1.11\javaxt-core-2.1.11.jar"


mvn -B -ntp "-Dmaven.repo.local=$m2" -pl dips_api_service -am -DskipTests clean package
