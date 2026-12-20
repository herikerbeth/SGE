<?php

declare(strict_types=1);

namespace Sge\Importer;

final class Validator
{
    public static function toLower(string $value): string
    {
        return function_exists('mb_strtolower')
            ? mb_strtolower($value, 'UTF-8')
            : strtolower($value);
    }

    public static function strLength(string $value): int
    {
        if (function_exists('mb_strlen')) {
            return mb_strlen($value, 'UTF-8');
        }

        if (function_exists('iconv_strlen')) {
            $len = iconv_strlen($value, 'UTF-8');
            if ($len !== false) {
                return $len;
            }
        }

        return strlen($value);
    }

    public static function normalizeCpf(string $rawCpf): string
    {
        return preg_replace('/\D+/', '', trim($rawCpf)) ?? '';
    }

    public static function isValidCpf(string $normalizedCpf): bool
    {
        if (strlen($normalizedCpf) !== 11 || !ctype_digit($normalizedCpf)) {
            return false;
        }

        if (preg_match('/^(\d)\1{10}$/', $normalizedCpf) === 1) {
            return false;
        }

        $digits = array_map('intval', str_split($normalizedCpf));

        $sum1 = 0;
        for ($i = 0; $i < 9; $i++) {
            $sum1 += $digits[$i] * (10 - $i);
        }
        $rem1 = ($sum1 * 10) % 11;
        $d1 = $rem1 === 10 ? 0 : $rem1;
        if ($digits[9] !== $d1) {
            return false;
        }

        $sum2 = 0;
        for ($i = 0; $i < 10; $i++) {
            $sum2 += $digits[$i] * (11 - $i);
        }
        $rem2 = ($sum2 * 10) % 11;
        $d2 = $rem2 === 10 ? 0 : $rem2;

        return $digits[10] === $d2;
    }

    /**
     * @param array<string, mixed> $row
     * @return array{ok: bool, error?: string, data?: array{nome_completo: string, cpf: string, email: ?string, telefone: ?string, data_nascimento: ?string}}
     */
    public static function validateRow(array $row): array
    {
        $nome = trim((string) ($row['nome_completo'] ?? ''));
        if ($nome === '' || self::strLength($nome) < 3) {
            return ['ok' => false, 'error' => 'nome_completo obrigatório (mínimo 3 caracteres).'];
        }

        $cpf = self::normalizeCpf((string) ($row['cpf'] ?? ''));
        if (!self::isValidCpf($cpf)) {
            return ['ok' => false, 'error' => 'CPF inválido ou ausente.'];
        }

        $emailRaw = trim((string) ($row['email'] ?? ''));
        $email = null;
        if ($emailRaw !== '') {
            if (filter_var($emailRaw, FILTER_VALIDATE_EMAIL) === false) {
                return ['ok' => false, 'error' => 'E-mail em formato inválido.'];
            }
            $email = self::toLower($emailRaw);
        }

        $telefoneRaw = trim((string) ($row['telefone'] ?? ''));
        $telefone = $telefoneRaw !== '' ? $telefoneRaw : null;

        $dataNascRaw = trim((string) ($row['data_nascimento'] ?? ''));
        $dataNascimento = null;
        if ($dataNascRaw !== '') {
            $dt = \DateTimeImmutable::createFromFormat('Y-m-d', $dataNascRaw);
            if ($dt === false || $dt->format('Y-m-d') !== $dataNascRaw) {
                return ['ok' => false, 'error' => 'data_nascimento deve seguir o formato YYYY-MM-DD.'];
            }
            $dataNascimento = $dataNascRaw;
        }

        return [
            'ok' => true,
            'data' => [
                'nome_completo' => $nome,
                'cpf' => $cpf,
                'email' => $email,
                'telefone' => $telefone,
                'data_nascimento' => $dataNascimento,
            ],
        ];
    }
}