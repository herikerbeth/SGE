<?php

declare(strict_types=1);

namespace Sge\Importer;

use PDO;
use RuntimeException;

final class Database
{
    public static function connect(string $projectRoot): PDO
    {
        $env = self::loadEnv($projectRoot . '/backend/.env');

        $host = self::resolveEnv($env, ['POSTGRES_HOST', 'DB_HOST'], '127.0.0.1');
        $port = self::resolveEnv($env, ['POSTGRES_PORT', 'DB_PORT'], '5432');
        $dbName = self::resolveEnv($env, ['POSTGRES_DB', 'DB_NAME'], 'sge_db');
        $user = self::resolveEnv($env, ['POSTGRES_USER', 'DB_USER'], 'sge_user');
        $password = self::resolveEnv($env, ['POSTGRES_PASSWORD', 'DB_PASSWORD']);

        if ($password === '') {
            throw new RuntimeException(
                'Senha do banco não encontrada nas variáveis de ambiente nem em backend/.env.'
            );
        }

        $dsn = sprintf('pgsql:host=%s;port=%s;dbname=%s', $host, $port, $dbName);

        return new PDO($dsn, $user, $password, [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            PDO::ATTR_EMULATE_PREPARES => false,
        ]);
    }

    /**
     * @param array<string, string> $env
     * @param list<string> $keys
     */
    private static function resolveEnv(array $env, array $keys, string $default = ''): string
    {
        foreach ($keys as $key) {
            $value = $_ENV[$key] ?? getenv($key);
            if (is_string($value) && $value !== '') {
                return $value;
            }
            if (isset($env[$key]) && $env[$key] !== '') {
                return $env[$key];
            }
        }

        return $default;
    }

    /**
     * @return array<string, string>
     */
    private static function loadEnv(string $envPath): array
    {
        if (!is_file($envPath) || !is_readable($envPath)) {
            return [];
        }

        $lines = file($envPath, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES);
        if ($lines === false) {
            return [];
        }

        $values = [];
        foreach ($lines as $line) {
            $trimmed = trim($line);
            if ($trimmed === '' || str_starts_with($trimmed, '#')) {
                continue;
            }
            $parts = explode('=', $trimmed, 2);
            if (count($parts) !== 2) {
                continue;
            }
            $key = trim($parts[0]);
            $val = trim($parts[1]);
            $val = trim($val, "\"'");
            $values[$key] = $val;
        }

        return $values;
    }
}