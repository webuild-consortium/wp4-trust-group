package eu.webuild.wp4.dss;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Objects;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import org.slf4j.event.Level;

import eu.europa.esig.dss.alert.LogOnStatusAlert;
import eu.europa.esig.dss.enumerations.Indication;
import eu.europa.esig.dss.model.DSSDocument;
import eu.europa.esig.dss.model.FileDocument;
import eu.europa.esig.dss.model.x509.CertificateToken;
import eu.europa.esig.dss.simplereport.SimpleReport;
import eu.europa.esig.dss.spi.DSSUtils;
import eu.europa.esig.dss.spi.validation.CertificateVerifier;
import eu.europa.esig.dss.spi.validation.CommonCertificateVerifier;
import eu.europa.esig.dss.spi.x509.CommonTrustedCertificateSource;
import eu.europa.esig.dss.validation.SignedDocumentValidator;
import eu.europa.esig.dss.validation.reports.Reports;

/**
 * CLI wrapper around EU DSS for XAdES/JAdES validation against explicit PEM
 * trust anchors. Does not load the EU OJ LOTL / TSL.
 *
 * <p>Env (or matching CLI flags):
 * <ul>
 *   <li>{@code DSS_SIGNED_FILE} — signed XML / compact JWS / JAdES JSON</li>
 *   <li>{@code DSS_TRUST_ANCHORS} — PEM file (one or more certificates)</li>
 *   <li>{@code DSS_REQUIRE_INDICATION} — default {@code TOTAL_PASSED}</li>
 *   <li>{@code DSS_REPORT_DIR} — optional directory for Simple Report artifacts</li>
 * </ul>
 */
public final class DssValidate {

	private static final Pattern PEM_CERT = Pattern.compile(
			"-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----",
			Pattern.DOTALL);

	private DssValidate() {
	}

	public static void main(String[] args) throws Exception {
		CliOptions opts = CliOptions.parse(args);
		Path signedFile = opts.signedFile;
		Path trustAnchors = opts.trustAnchors;
		String required = opts.requireIndication;
		Path reportDir = opts.reportDir;

		if (signedFile == null || trustAnchors == null) {
			System.err.println("Usage: dss-validate --signed-file <path> --trust-anchors <pem> "
					+ "[--require-indication TOTAL_PASSED|PASSED] [--report-dir <dir>]");
			System.err.println("Or set DSS_SIGNED_FILE, DSS_TRUST_ANCHORS, DSS_REQUIRE_INDICATION, DSS_REPORT_DIR.");
			System.exit(2);
		}
		if (!Files.isRegularFile(signedFile)) {
			fail("Signed file not found: " + signedFile);
		}
		if (!Files.isRegularFile(trustAnchors)) {
			fail("Trust-anchor PEM not found: " + trustAnchors);
		}

		List<CertificateToken> anchors = loadPemCertificates(trustAnchors);
		if (anchors.isEmpty()) {
			fail("No certificates found in " + trustAnchors);
		}

		CommonTrustedCertificateSource trusted = new CommonTrustedCertificateSource();
		for (CertificateToken cert : anchors) {
			trusted.addCertificate(cert);
		}

		CertificateVerifier verifier = new CommonCertificateVerifier();
		// Pilot trust model: only the configured PEMs. No EU LOTL / OJ keystore.
		verifier.setTrustedCertSources(trusted);
		// Offline-friendly: Baseline-B pilot signatures have no embedded revocation;
		// the signing cert is expected to be (or chain to) a configured trust anchor.
		verifier.setCheckRevocationForUntrustedChains(false);
		verifier.setAlertOnMissingRevocationData(new LogOnStatusAlert(Level.WARN));
		verifier.setAIASource(null);
		verifier.setOcspSource(null);
		verifier.setCrlSource(null);

		DSSDocument document = new FileDocument(signedFile.toFile());
		SignedDocumentValidator validator = SignedDocumentValidator.fromDocument(document);
		validator.setCertificateVerifier(verifier);

		Reports reports = validator.validateDocument();
		SimpleReport simple = reports.getSimpleReport();

		List<Map<String, String>> signatures = new ArrayList<>();
		boolean allOk = !simple.getSignatureIdList().isEmpty();
		for (String sigId : simple.getSignatureIdList()) {
			Indication indication = simple.getIndication(sigId);
			String sub = Objects.toString(simple.getSubIndication(sigId), "");
			Map<String, String> row = new LinkedHashMap<>();
			row.put("id", sigId);
			row.put("indication", indication == null ? "" : indication.name());
			row.put("subIndication", sub);
			signatures.add(row);
			if (!matchesRequired(indication, required)) {
				allOk = false;
			}
		}
		if (simple.getSignatureIdList().isEmpty()) {
			System.err.println("DSS found no signatures in " + signedFile);
			allOk = false;
		}

		String summaryJson = toSummaryJson(signedFile, trustAnchors, required, signatures, allOk);
		System.out.println(summaryJson);

		if (reportDir != null) {
			Files.createDirectories(reportDir);
			String stem = sanitizeStem(signedFile.getFileName().toString());
			Path xmlOut = reportDir.resolve(stem + "-simple-report.xml");
			Path jsonOut = reportDir.resolve(stem + "-summary.json");
			Files.writeString(xmlOut, reports.getXmlSimpleReport(), StandardCharsets.UTF_8);
			Files.writeString(jsonOut, summaryJson + System.lineSeparator(), StandardCharsets.UTF_8);
			System.err.println("Wrote " + xmlOut);
			System.err.println("Wrote " + jsonOut);
		}

		System.exit(allOk ? 0 : 1);
	}

	static boolean matchesRequired(Indication indication, String requiredRaw) {
		if (indication == null) {
			return false;
		}
		String required = requiredRaw.trim().toUpperCase(Locale.ROOT);
		String actual = indication.name();
		if (required.equals(actual)) {
			return true;
		}
		// Allow TOTAL_PASSED when the caller only asked for PASSED (crypto + trust).
		if ("PASSED".equals(required) && Indication.TOTAL_PASSED == indication) {
			return true;
		}
		return false;
	}

	static List<CertificateToken> loadPemCertificates(Path pemPath) throws IOException {
		String content = Files.readString(pemPath, StandardCharsets.US_ASCII);
		List<CertificateToken> certs = new ArrayList<>();
		Matcher matcher = PEM_CERT.matcher(content);
		while (matcher.find()) {
			certs.add(DSSUtils.loadCertificate(matcher.group().getBytes(StandardCharsets.US_ASCII)));
		}
		if (certs.isEmpty()) {
			certs.add(DSSUtils.loadCertificate(Files.readAllBytes(pemPath)));
		}
		return certs;
	}

	private static String sanitizeStem(String name) {
		String stem = name.replaceAll("[^A-Za-z0-9._-]+", "_");
		if (stem.isBlank()) {
			return "signed";
		}
		return stem;
	}

	private static String toSummaryJson(
			Path signedFile,
			Path trustAnchors,
			String required,
			List<Map<String, String>> signatures,
			boolean passed) {
		StringBuilder sb = new StringBuilder();
		sb.append('{');
		sb.append("\"signedFile\":").append(jsonString(signedFile.toString())).append(',');
		sb.append("\"trustAnchors\":").append(jsonString(trustAnchors.toString())).append(',');
		sb.append("\"requireIndication\":").append(jsonString(required)).append(',');
		sb.append("\"passed\":").append(passed).append(',');
		sb.append("\"signatures\":[");
		for (int i = 0; i < signatures.size(); i++) {
			if (i > 0) {
				sb.append(',');
			}
			Map<String, String> row = signatures.get(i);
			sb.append('{')
					.append("\"id\":").append(jsonString(row.get("id"))).append(',')
					.append("\"indication\":").append(jsonString(row.get("indication"))).append(',')
					.append("\"subIndication\":").append(jsonString(row.get("subIndication")))
					.append('}');
		}
		sb.append("]}");
		return sb.toString();
	}

	private static String jsonString(String value) {
		String v = value == null ? "" : value;
		StringBuilder sb = new StringBuilder("\"");
		for (int i = 0; i < v.length(); i++) {
			char c = v.charAt(i);
			switch (c) {
			case '\\':
			case '"':
				sb.append('\\').append(c);
				break;
			case '\n':
				sb.append("\\n");
				break;
			case '\r':
				sb.append("\\r");
				break;
			case '\t':
				sb.append("\\t");
				break;
			default:
				if (c < 0x20) {
					sb.append(String.format(Locale.ROOT, "\\u%04x", (int) c));
				} else {
					sb.append(c);
				}
			}
		}
		sb.append('"');
		return sb.toString();
	}

	private static void fail(String message) {
		System.err.println(message);
		System.exit(2);
	}

	private static final class CliOptions {
		Path signedFile;
		Path trustAnchors;
		String requireIndication = "TOTAL_PASSED";
		Path reportDir;

		static CliOptions parse(String[] args) {
			CliOptions opts = new CliOptions();
			String envSigned = System.getenv("DSS_SIGNED_FILE");
			String envTrust = System.getenv("DSS_TRUST_ANCHORS");
			String envReq = System.getenv("DSS_REQUIRE_INDICATION");
			String envReport = System.getenv("DSS_REPORT_DIR");
			if (envSigned != null && !envSigned.isBlank()) {
				opts.signedFile = Path.of(envSigned);
			}
			if (envTrust != null && !envTrust.isBlank()) {
				opts.trustAnchors = Path.of(envTrust);
			}
			if (envReq != null && !envReq.isBlank()) {
				opts.requireIndication = envReq;
			}
			if (envReport != null && !envReport.isBlank()) {
				opts.reportDir = Path.of(envReport);
			}

			for (int i = 0; i < args.length; i++) {
				String arg = args[i];
				switch (arg) {
				case "--signed-file":
					opts.signedFile = Path.of(requireValue(args, ++i, arg));
					break;
				case "--trust-anchors":
					opts.trustAnchors = Path.of(requireValue(args, ++i, arg));
					break;
				case "--require-indication":
					opts.requireIndication = requireValue(args, ++i, arg);
					break;
				case "--report-dir":
					opts.reportDir = Path.of(requireValue(args, ++i, arg));
					break;
				case "--help":
				case "-h":
					System.out.println("dss-validate --signed-file <path> --trust-anchors <pem> "
							+ "[--require-indication TOTAL_PASSED] [--report-dir <dir>]");
					System.exit(0);
					break;
				default:
					System.err.println("Unknown argument: " + arg);
					System.exit(2);
				}
			}
			return opts;
		}

		private static String requireValue(String[] args, int index, String flag) {
			if (index >= args.length) {
				System.err.println("Missing value for " + flag);
				System.exit(2);
			}
			return args[index];
		}
	}
}
