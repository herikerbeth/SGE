<?php

declare(strict_types=1);

require_once __DIR__ . '/src/Validator.php';
require_once __DIR__ . '/src/Database.php';

use Sge\Importer\Database;
use Sge\Importer\Validator;

if ($argc < 2) {
    fwrite(STDERR, "Uso: php importer-php/import.php <caminho-do-arquivo.csv>\n");
    exit(1);
}

$csvPath = $argv[1];
if (!is_file($csvPath) || !is_readable($csvPath)) {
    fwrite(STDERR, "Erro: arquivo não encontrado ou sem permissão de leitura: {$csvPath}\n");
    exit(1);
}

$projectRoot = dirname(__DIR__);

try {
    $pdo = Database::connect($projectRoot);
} catch (Throwable $e) {
    fwrite(STDERR, "Erro ao conectar no PostgreSQL: {$e->getMessage()}\n");
    exit(1);
}

$handle = fopen($csvPath, 'rb');
if ($handle === false) {
    fwrite(STDERR, "Erro: não foi possível abrir o arquivo CSV.\n");
    exit(1);
}

$header = fgetcsv($handle, 0, ',', '"', '\\');
if ($header === false) {
    fclose($handle);
    fwrite(STDERR, "Erro: arquivo CSV vazio.\n");
    exit(1);
}

// Normaliza cabeçalhos (remove BOM UTF-8 se existir, espaços e converte para minúsculas)
$header = array_map(static function (?string $col): string {
    $cleaned = ltrim($col ?? '', "\xEF\xBB\xBF");
    return Validator::toLower(trim($cleaned));
}, $header);

$requiredColumns = ['nome_completo', 'cpf'];
foreach ($requiredColumns as $reqCol) {
    if (!in_array($reqCol, $header, true)) {
        fclose($handle);
        fwrite(STDERR, "Erro: coluna obrigatória ausente no CSV: {$reqCol}\n");
        exit(1);
    }
}

$insertSql = <<<'SQL'
    INSERT INTO alunos (nome_completo, cpf, email, telefone, data_nascimento)
    VALUES (:nome_completo, :cpf, :email, :telefone, :data_nascimento)
SQL;
$stmt = $pdo->prepare($insertSql);

$lineNumber = 1;
$stats = [
    'processadas' => 0,
    'inseridas' => 0,
    'duplicadas' => 0,
    'invalidas' => 0,
];
$errors = [];

while (($rawRow = fgetcsv($handle, 0, ',', '"', '\\')) !== false) {
    $lineNumber++;

    // Ignora linhas totalmente em branco
    if ($rawRow === [null] || count(array_filter($rawRow, static fn($v) => trim((string) $v) !== '')) === 0) {
        continue;
    }

    $stats['processadas']++;

    if (count($rawRow) < count($header)) {
        $rawRow = array_pad($rawRow, count($header), '');
    } elseif (count($rawRow) > count($header)) {
        $rawRow = array_slice($rawRow, 0, count($header));
    }

    $row = array_combine($header, $rawRow);
    $validation = Validator::validateRow($row);

    if (!$validation['ok']) {
        $stats['invalidas']++;
        $errors[] = "Linha {$lineNumber}: {$validation['error']}";
        continue;
    }

    $data = $validation['data'];

    try {
        $stmt->execute([
            ':nome_completo' => $data['nome_completo'],
            ':cpf' => $data['cpf'],
            ':email' => $data['email'],
            ':telefone' => $data['telefone'],
            ':data_nascimento' => $data['data_nascimento'],
        ]);
        $stats['inseridas']++;
    } catch (PDOException $e) {
        // SQLSTATE 23505 = unique_violation no PostgreSQL (CPF duplicado)
        if ($e->getCode() === '23505') {
            $stats['duplicadas']++;
            $errors[] = "Linha {$lineNumber}: CPF {$data['cpf']} já cadastrado (ignorado).";
        } else {
            $stats['invalidas']++;
            $errors[] = "Linha {$lineNumber}: erro no banco ({$e->getMessage()}).";
        }
    }
}

fclose($handle);

echo "=== Resumo da Importação ===\n";
echo "Processadas: {$stats['processadas']}\n";
echo "Inseridas:   {$stats['inseridas']}\n";
echo "Duplicadas:  {$stats['duplicadas']}\n";
echo "Inválidas:   {$stats['invalidas']}\n";

if ($errors !== []) {
    echo "\n=== Detalhes / Erros ===\n";
    foreach ($errors as $error) {
        echo "- {$error}\n";
    }
}