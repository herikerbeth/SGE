# Dicionário de Dados

## 1. Visão Geral e Convenções

Este documento define a estrutura lógica e física do banco de dados relacional do **Sistema de Gestão Educacional (SGE)** no escopo do **MVP**, implementado em **PostgreSQL**.

* **Escopo do modelo:** Focado nas três entidades centrais definidas nos requisitos do sistema (`alunos`, `cursos` e `matriculas`).
* **Diagrama de referência:** `docs/diagramas/DER/DER.jpeg`.
* **Chaves primárias:** Todas as tabelas utilizam chaves primárias substitutas (`id_*`) do tipo `BIGINT` geradas automaticamente (`GENERATED ALWAYS AS IDENTITY`).
* **Identificadores de negócio:** O `cpf` é tratado como identificador único natural do aluno (`UNIQUE`), armazenado de forma normalizada apenas com 11 dígitos numéricos.
* **Padronização de domínios:** Valores categóricos (`modalidade` e `status`) são padronizados em letras minúsculas e sem acentuação para simplificar filtros, consultas SQL e validações entre backend e banco de dados.
* **Preservação de histórico:** Registros de matrículas com status `cancelada` ou `concluida` são mantidos na tabela `matriculas` para fins de consulta e relatórios administrativos.

---

## 2. Tabelas e Atributos

### 2.1. Tabela `alunos`

Armazena os dados cadastrais dos alunos gerenciados pelo SGE (`RF001` a `RF005`), servindo de base para matrículas, auditoria de qualidade de dados e importação via arquivo CSV.

| Coluna | Tipo PostgreSQL | Nulidade | Padrão | Descrição | Rastreabilidade |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `id_aluno` | `BIGINT GENERATED ALWAYS AS IDENTITY` | `NOT NULL` | Auto-incremento | Identificador único interno do aluno (chave primária substituta). | Chave técnica |
| `nome_completo` | `VARCHAR(150)` | `NOT NULL` | — | Nome completo do aluno. | `RF001`, `RN005` |
| `cpf` | `CHAR(11)` | `NOT NULL` | — | Cadastro de Pessoa Física do aluno (11 dígitos numéricos, sem pontuação, único e validado). | `RF001`, `RF003`, `RF016`, `RF024`, `RN001`–`RN003` |
| `email` | `VARCHAR(150)` | `NULL` | — | Endereço de e-mail do aluno (opcional no cadastro; validado quando informado). | `RF001`, `RF017`, `RN004` |
| `telefone` | `VARCHAR(20)` | `NULL` | — | Telefone de contato do aluno. | `RF001` |
| `data_nascimento` | `DATE` | `NULL` | — | Data de nascimento do aluno. | `RF001` |
| `data_cadastro` | `DATE` | `NOT NULL` | `CURRENT_DATE` | Data em que o aluno foi cadastrado no sistema. | `RF001` |

---

### 2.2. Tabela `cursos`

Armazena os cursos ofertados no SGE (`RF006` a `RF010`), incluindo carga horária, modalidade de ensino e situação cadastral (`ativo` ou `inativo`).

| Coluna | Tipo PostgreSQL | Nulidade | Padrão | Descrição | Rastreabilidade |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `id_curso` | `BIGINT GENERATED ALWAYS AS IDENTITY` | `NOT NULL` | Auto-incremento | Identificador único interno do curso (chave primária substituta). | Chave técnica |
| `nome_curso` | `VARCHAR(150)` | `NOT NULL` | — | Nome identificador do curso. | `RF006`, `RF008`, `RN007` |
| `descricao` | `TEXT` | `NULL` | — | Descrição detalhada do conteúdo ou objetivo do curso. | `RF006` |
| `carga_horaria` | `INTEGER` | `NOT NULL` | — | Carga horária total do curso em horas (deve ser maior que zero). | `RF006`, `RN008` |
| `modalidade` | `VARCHAR(20)` | `NOT NULL` | — | Modalidade de oferta do curso (`presencial`, `ead` ou `hibrido`). | `RF006` |
| `status` | `VARCHAR(20)` | `NOT NULL` | `'ativo'` | Status operacional do curso (`ativo` ou `inativo`). | `RF006`, `RF010`, `RN009`–`RN011` |

---

### 2.3. Tabela `matriculas`

Tabela associativa entre `alunos` e `cursos` (`RF011` a `RF015`). Registra o vínculo educacional, a data da matrícula e seu status ao longo do ciclo de vida (`ativa`, `cancelada` ou `concluida`).

| Coluna | Tipo PostgreSQL | Nulidade | Padrão | Descrição | Rastreabilidade |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `id_matricula` | `BIGINT GENERATED ALWAYS AS IDENTITY` | `NOT NULL` | Auto-incremento | Identificador único interno da matrícula (chave primária substituta). | Chave técnica |
| `id_aluno` | `BIGINT` | `NOT NULL` | — | Chave estrangeira que referencia `alunos(id_aluno)`. | `RF011`, `RN006`, `RN012`, `RN020` |
| `id_curso` | `BIGINT` | `NOT NULL` | — | Chave estrangeira que referencia `cursos(id_curso)`. | `RF011`, `RN011`, `RN013`, `RN020` |
| `data_matricula` | `DATE` | `NOT NULL` | `CURRENT_DATE` | Data em que a matrícula foi registrada. | `RF011` |
| `status` | `VARCHAR(20)` | `NOT NULL` | `'ativa'` | Situação atual da matrícula (`ativa`, `cancelada` ou `concluida`). | `RF011`, `RF014`, `RN016`–`RN019` |

---

## 3. Relacionamentos e Cardinalidades

* **`alunos` (1) — (0..N) `matriculas`:** Um aluno pode possuir zero ou várias matrículas (em cursos distintos ou em momentos diferentes). Cada matrícula pertence obrigatoriamente a um único aluno.
* **`cursos` (1) — (0..N) `matriculas`:** Um curso pode possuir zero ou várias matrículas vinculadas. Cada matrícula pertence obrigatoriamente a um único curso.
* **`alunos` (N) — (N) `cursos` (resolvido via `matriculas`):** A entidade `matriculas` resolve o relacionamento muitos-para-muitos entre alunos e cursos, armazenando atributos próprios do vínculo (`data_matricula` e `status`) e permitindo a preservação do histórico.

---

## 4. Restrições de Integridade e Índices

### 4.1. Chaves Primárias (`PRIMARY KEY`)

| Nome da Restrição | Tabela | Coluna | Descrição |
| :--- | :--- | :--- | :--- |
| `pk_alunos` | `alunos` | `id_aluno` | Identifica unicamente cada registro de aluno. |
| `pk_cursos` | `cursos` | `id_curso` | Identifica unicamente cada registro de curso. |
| `pk_matriculas` | `matriculas` | `id_matricula` | Identifica unicamente cada registro de matrícula. |

### 4.2. Chaves Estrangeiras (`FOREIGN KEY`)

| Nome da Restrição | Tabela Origem | Coluna | Referência | Ação Referencial | Regra de Negócio |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `fk_matriculas_aluno` | `matriculas` | `id_aluno` | `alunos(id_aluno)` | `ON DELETE RESTRICT ON UPDATE CASCADE` | Impede excluir aluno que possua matrículas vinculadas sem tratamento prévio (`RN006`, `RN020`). |
| `fk_matriculas_curso` | `matriculas` | `id_curso` | `cursos(id_curso)` | `ON DELETE RESTRICT ON UPDATE CASCADE` | Impede excluir curso com histórico de matrículas (`RN011`, `RN020`). |

### 4.3. Restrições de Unicidade (`UNIQUE` e Índice Único Parcial)

| Nome da Restrição / Índice | Tabela | Coluna(s) | Tipo / Condição | Regra de Negócio |
| :--- | :--- | :--- | :--- | :--- |
| `uq_alunos_cpf` | `alunos` | `cpf` | `UNIQUE` | Garante que cada CPF seja único na base de alunos (`RN002`, `RN030`). |
| `uq_matriculas_ativa_aluno_curso` | `matriculas` | `(id_aluno, id_curso)` | Índice único parcial (`WHERE status = 'ativa'`) | Impede duas matrículas ativas simultâneas do mesmo aluno no mesmo curso (`RN015`), permitindo histórico de matrículas `cancelada` ou `concluida`. |

### 4.4. Restrições de Domínio (`CHECK`)

| Nome da Restrição | Tabela | Expressão | Regra de Negócio |
| :--- | :--- | :--- | :--- |
| `chk_alunos_cpf_formato` | `alunos` | `cpf ~ '^[0-9]{11}$'` | Garante que o CPF armazenado contenha exatamente 11 dígitos numéricos (`RN003`). |
| `chk_cursos_carga_horaria` | `cursos` | `carga_horaria > 0` | Exige carga horária positiva (`RN008`). |
| `chk_cursos_modalidade` | `cursos` | `modalidade IN ('presencial', 'ead', 'hibrido')` | Restringe a modalidade aos valores previstos (`RF006`). |
| `chk_cursos_status` | `cursos` | `status IN ('ativo', 'inativo')` | Restringe o status do curso (`RN009`). |
| `chk_matriculas_status` | `matriculas` | `status IN ('ativa', 'cancelada', 'concluida')` | Restringe o status da matrícula (`RN016`). |

### 4.5. Índices Recomendados para Consultas e Relatórios

| Nome do Índice | Tabela | Coluna(s) | Finalidade |
| :--- | :--- | :--- | :--- |
| `idx_alunos_nome_completo` | `alunos` | `nome_completo` | Otimiza buscas de alunos por nome (`RF003`). |
| `idx_cursos_nome_curso` | `cursos` | `nome_curso` | Otimiza consultas de cursos por nome (`RF008`). |
| `idx_cursos_status` | `cursos` | `status` | Acelera a contagem de cursos ativos no painel administrativo (`RF025`, `RN034`). |
| `idx_matriculas_id_aluno` | `matriculas` | `id_aluno` | Otimiza junções e filtros de matrículas por aluno (`RF015`). |
| `idx_matriculas_id_curso` | `matriculas` | `id_curso` | Otimiza junções, filtros e agrupamentos por curso (`RF015`, `RF026`, `RN039`). |
| `idx_matriculas_status` | `matriculas` | `status` | Otimiza indicadores por status (`RF025`, `RN036`–`RN038`). |
| `idx_matriculas_curso_status` | `matriculas` | `(id_curso, status)` | Otimiza relatórios filtrados simultaneamente por curso e status (`RF027`). |

---

## 5. Domínios e Regras de Formatação

| Campo | Valores / Formato Permitido | Observações |
| :--- | :--- | :--- |
| `alunos.cpf` | `00000000000` (11 dígitos numéricos) | Máscara removida antes da persistência; dígitos verificadores validados na camada de aplicação (`RN003`). |
| `alunos.email` | Formato padrão RFC (`usuario@dominio.com`) ou `NULL` | Opcional; quando preenchido, deve ser validado pela API e sinalizado na auditoria se inválido (`RN004`, `RF017`). |
| `alunos.data_nascimento` | `AAAA-MM-DD` (`DATE`) ou `NULL` | Deve representar uma data válida. |
| `alunos.data_cadastro` | `AAAA-MM-DD` (`DATE`) | Preenchida automaticamente com a data corrente caso não seja informada. |
| `cursos.modalidade` | `presencial`, `ead`, `hibrido` | Valores armazenados em minúsculas e sem acento. |
| `cursos.status` | `ativo`, `inativo` | Cursos com status `inativo` não aceitam novas matrículas (`RN010`, `RN014`). |
| `matriculas.status` | `ativa`, `cancelada`, `concluida` | Apenas `ativa` é contabilizada como matrícula vigente; `cancelada` e `concluida` compõem o histórico (`RN018`, `RN019`). |

---

## 6. Evoluções Futuras (Fora do Escopo do MVP)

As estruturas abaixo não fazem parte do banco de dados do MVP, mas podem ser incorporadas em evoluções futuras sem quebra de compatibilidade com as chaves substitutas atuais:

* Persistência de execuções de auditoria e logs de importação CSV (`RF018`–`RF023`).
* Inclusão das entidades `unidades` e `turmas` para desdobramento operacional de oferta de cursos.
* Histórico detalhado de transições de status e emissão de certificados.